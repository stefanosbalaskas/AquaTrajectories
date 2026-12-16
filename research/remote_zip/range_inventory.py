"""Read bounded ZIP central-directory inventories from HTTP range sources.

No archive extraction, full download, or whole-archive MD5 claim.
Requires exact HTTP 206 responses and a stable object validator.
Uses Python zipfile's ZIP64 support through a seekable remote file.
"""
import argparse
import collections
import io
import hashlib
import json
import pathlib
import re
import urllib.parse
import urllib.request
import zipfile

class RemoteZip(io.RawIOBase):
    def __init__(self,url,max_transfer=32*1024**2,block_size=256*1024,max_cache=8,inventory_without_validator=False):
        super().__init__()
        self.url=url;self.budget=max_transfer;self.block_size=block_size
        self.max_cache=max_cache;self.cache=collections.OrderedDict()
        self.transferred=0;self.pos=0;self.requests=0;self.length=None
        self.validator=None;self.inventory_without_validator=inventory_without_validator
        self.validator_initialized=False
        self._request(0,0)
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        pos=offset if whence==0 else self.pos+offset if whence==1 else self.length+offset if whence==2 else None
        if pos is None or pos<0:raise ValueError("invalid seek")
        self.pos=pos;return pos
    def _request(self,start,end):
        size=end-start+1
        if size<1 or self.transferred+size>self.budget or self.requests>=4096:
            raise ValueError("remote transfer/request budget exceeded")
        headers={"Range":f"bytes={start}-{end}","Accept-Encoding":"identity","User-Agent":"AquaTrajectories-range-audit"}
        if self.validator and self.validator[0]!="absent":headers["If-Range"]=self.validator[1]
        req=urllib.request.Request(self.url,headers=headers)
        self.requests+=1
        with urllib.request.urlopen(req,timeout=40) as response:
            if response.status!=206:raise ValueError("server did not honor byte range")
            if response.headers.get("Content-Encoding","identity").lower()!="identity":
                raise ValueError("unexpected content encoding")
            m=re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)",response.headers.get("Content-Range",""))
            if not m:raise ValueError("invalid Content-Range")
            a,b,total=map(int,m.groups())
            if (a,b)!=(start,end) or total<=end:raise ValueError("unexpected range or length")
            if self.length is not None and total!=self.length:raise ValueError("remote length changed")
            self.length=total
            etag=response.headers.get("ETag")
            if etag and not etag.startswith("W/"):validator=("ETag",etag)
            elif response.headers.get("Last-Modified"):validator=("Last-Modified",response.headers["Last-Modified"])
            elif self.inventory_without_validator:validator=("absent",None)
            else:raise ValueError("no stable remote object validator")
            if self.validator_initialized and validator!=self.validator:raise ValueError("remote object validator changed")
            self.validator=validator;self.validator_initialized=True
            # Account for the exact requested bytes even when response is short.
            self.transferred+=size
            data=response.read(size+1)
            if len(data)!=size:raise ValueError("short or oversized range response")
            return data
    def read(self,n=-1):
        if self.closed:raise ValueError("closed stream")
        remain=max(0,self.length-self.pos)
        n=remain if n is None or n<0 else min(n,remain)
        if n>self.budget:raise ValueError("single-read budget exceeded")
        out=bytearray()
        while n:
            start=self.pos//self.block_size*self.block_size
            if start not in self.cache:
                self.cache[start]=self._request(start,min(self.length-1,start+self.block_size-1))
                if len(self.cache)>self.max_cache:self.cache.popitem(last=False)
            self.cache.move_to_end(start)
            buf=self.cache[start]
            offset=self.pos-start;take=min(n,len(buf)-offset)
            if take<=0:raise ValueError("invalid remote buffer")
            out.extend(buf[offset:offset+take]);self.pos+=take;n-=take
        return bytes(out)

def inventory(url,max_transfer=32*1024**2,inventory_without_validator=False):
    with RemoteZip(url,max_transfer=max_transfer,inventory_without_validator=inventory_without_validator) as remote:
        with zipfile.ZipFile(remote) as z:
            seen=set();bags=[];directory=[];files=[]
            for x in z.infolist():
                p=pathlib.PurePosixPath(x.filename)
                if p.is_absolute() or ".." in p.parts or "\\" in x.filename or x.filename in seen:
                    raise ValueError("unsafe or duplicate ZIP path")
                seen.add(x.filename)
                directory.append([x.filename,x.header_offset,x.compress_size,x.file_size,x.CRC,x.compress_type,x.flag_bits,x.external_attr,list(x.date_time)])
                if not x.is_dir():
                    row={"member":x.filename,"compressed_bytes":x.compress_size,
                        "uncompressed_bytes":x.file_size,"crc32":f"{x.CRC:08x}",
                        "method":x.compress_type,"header_offset":x.header_offset}
                    files.append(row)
                    if x.filename.lower().endswith(".bag"):bags.append(row)
            return {"archive_bytes":remote.length,"range_transfer_bytes":remote.transferred,
                "range_requests":remote.requests,"validator":remote.validator,
                "members":len(seen),"bag_members":bags,"file_inventory":files,
                "directory_fingerprint_sha256":hashlib.sha256(json.dumps(directory,ensure_ascii=True,separators=(",",":")).encode()).hexdigest(),
                "whole_archive_checksum_verified":False,"member_contents_read":False}

# Known version records. Discover additional explicit related identifiers from
# the core metadata instead of guessing an unverified volume ID.
RECORDS=[19408363,19476620,19535330,19552820,19557524]
def record_meta(record):
    url=f"https://zenodo.org/api/records/{record}"
    req=urllib.request.Request(url,headers={"User-Agent":"AquaTrajectories-range-audit","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as f:raw=f.read(2*1024**2+1)
    if len(raw)>2*1024**2:raise ValueError("record metadata budget")
    obj=json.loads(raw)
    if int(obj["id"])!=record:raise ValueError("record identifier mismatch")
    return obj

def audit(record):
    obj=record_meta(record)
    result={"record":record,"doi":obj.get("doi"),"archives":[],"failures":[]}
    for item in obj.get("files",[]):
        name=item.get("key","")
        if not name.lower().endswith(".zip"):continue
        if not name or "/" in name or "\\" in name:raise ValueError("invalid archive key")
        url=f"https://zenodo.org/records/{record}/files/"+urllib.parse.quote(name,safe="")+"?download=1"
        try:
            # Only directory metadata, never member bytes, may use the
            # weaker repeated-read mode for immutable version records.
            if not isinstance(item.get("checksum"),str) or not re.fullmatch(r"md5:[a-f0-9]{32}",item["checksum"]):
                raise ValueError("missing published version checksum")
            inv=inventory(url,max_transfer=16*1024**2,inventory_without_validator=True)
            if int(item["size"])!=inv["archive_bytes"]:raise ValueError("published archive length mismatch")
            if inv["validator"][0]=="absent":
                repeat=inventory(url,max_transfer=16*1024**2,inventory_without_validator=True)
                if repeat["validator"]!=inv["validator"] or repeat["archive_bytes"]!=inv["archive_bytes"] or repeat["directory_fingerprint_sha256"]!=inv["directory_fingerprint_sha256"]:
                    raise ValueError("independent directory inventory mismatch")
                inv["range_transfer_bytes"]+=repeat["range_transfer_bytes"]
                inv["range_requests"]+=repeat["range_requests"]
                inv["identity_evidence"]="two matching directory reads; version metadata only; HTTP validator absent"
            else:inv["identity_evidence"]="stable HTTP object validator and version metadata"
            after=record_meta(record)
            matches=[x for x in after.get("files",[]) if x.get("key")==name]
            if len(matches)!=1 or any(matches[0].get(k)!=item.get(k) for k in ("key","size","checksum","id")):
                raise ValueError("version file metadata changed")
            inv.update({"name":name,"published_checksum":item.get("checksum"),"url":url,
                "version_metadata_rechecked":True,"member_extraction_authorized_by_inventory":False})
            result["archives"].append(inv)
        except (ValueError,OSError,zipfile.BadZipFile) as e:
            result["failures"].append({"name":name,"reason":str(e)})
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("record",type=int,choices=RECORDS)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    if a.output.exists():raise FileExistsError(a.output)
    result=audit(a.record)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_RANGE_INVENTORY",a.record,"archives",len(result["archives"]),"failures",len(result["failures"]))
    if not result["archives"]:raise SystemExit("No archive range inventory qualified")
