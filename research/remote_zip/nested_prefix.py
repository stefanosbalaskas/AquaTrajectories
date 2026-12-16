"""Inspect local headers of nested ZIPs with a strict bounded prefix.

An inner deflated ZIP cannot be randomly accessed without materializing its
outer member. This probe reads only the prefix up to the first nonempty file
(or an unsupported descriptor). It neither extracts a bag nor checks the
outer member CRC; this is discovery, not full source verification.
"""
import argparse,hashlib,io,json,pathlib,re,struct,zipfile,urllib.parse
from range_inventory import RemoteZip,record_meta

TARGETS=[
(19408363,"dataset_main_and_part_1.zip","dataset_to_zenodo/bagfiles/Dataset_A/part_1/2024_11_12.zip"),
(19476620,"PART_2.zip","PART_2/DATASET_A/2024_11_28/single_fish.zip"),
(19476620,"PART_2.zip","PART_2/DATASET_A/2025_05_08/single_fish.zip"),
(19552820,"PART_5.zip","PART_5/DATASET_B/single_fish/2025_08_21_p2.zip"),
(19552820,"PART_5.zip","PART_5/DATASET_B/single_fish/2025_08_21_p3.zip"),
]
MAX_RANGE=4*1024**2
MAX_PREFIX=1024**2
def read_exact(f,n):
    b=f.read(n)
    if len(b)!=n:raise ValueError("truncated local header")
    return b
def local_header(f):
    b=read_exact(f,30)
    signature,version,flags,method,mtime,mdate,crc,compressed,size,nlen,xlen=struct.unpack("<I5H3I2H",b)
    if signature!=0x04034b50:raise ValueError("expected local ZIP file header")
    if nlen<1 or nlen+xlen>131072:raise ValueError("header name/extra budget")
    raw=read_exact(f,nlen);extra=read_exact(f,xlen)
    name=raw.decode("utf-8" if flags&0x800 else "cp437")
    path=pathlib.PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name:raise ValueError("unsafe inner path")
    if flags&1:raise ValueError("encrypted inner member")
    if size==0xffffffff or compressed==0xffffffff:
        off=0;values=None
        while off+4<=len(extra):
            kind,n=struct.unpack_from("<HH",extra,off);off+=4
            if off+n>len(extra):raise ValueError("invalid extra field")
            if kind==1:
                if n%8:raise ValueError("malformed ZIP64 extra")
                values=list(struct.unpack("<"+"Q"*(n//8),extra[off:off+n]))
                break
            off+=n
        if values is None:raise ValueError("missing ZIP64 size")
        if size==0xffffffff:
            if not values:raise ValueError("ZIP64 uncompressed size missing")
            size=values.pop(0)
        if compressed==0xffffffff:
            if not values:raise ValueError("ZIP64 compressed size missing")
            compressed=values.pop(0)
    return dict(name=name,flags=flags,method=method,crc32=f"{crc:08x}",
        compressed_bytes=compressed,uncompressed_bytes=size,
        data_descriptor=bool(flags&8),header_bytes=30+nlen+xlen)

def inspect_prefix(stream):
    headers=[];read=0
    for _ in range(128):
        h=local_header(stream);headers.append(h);read+=h["header_bytes"]
        if read>MAX_PREFIX:raise ValueError("inner prefix budget")
        # Empty directories/files may be traversed only with known size.
        if h["data_descriptor"] or h["uncompressed_bytes"]>0:return headers
        n=h["compressed_bytes"]
        if n>MAX_PREFIX-read:raise ValueError("empty member compressed size budget")
        read_exact(stream,n);read+=n
    raise ValueError("too many empty entries")

def probe_once(record,archive,member):
    url=f"https://zenodo.org/records/{record}/files/"+urllib.parse.quote(archive,safe="")+"?download=1"
    with RemoteZip(url,max_transfer=MAX_RANGE,inventory_without_validator=True) as remote:
        with zipfile.ZipFile(remote) as z:
            info=z.getinfo(member)
            if info.flag_bits&1:raise ValueError("encrypted outer member")
            with z.open(info) as stream:
                headers=inspect_prefix(stream)
            return dict(archive_bytes=remote.length,transfer_bytes=remote.transferred,
                validator=remote.validator,outer_method=info.compress_type,
                outer_compressed_bytes=info.compress_size,outer_uncompressed_bytes=info.file_size,
                outer_crc32=f"{info.CRC:08x}",headers=headers)
def file_meta(record,archive):
    items=[x for x in record_meta(record).get("files",[]) if x.get("key")==archive]
    if len(items)!=1 or not re.fullmatch(r"md5:[a-f0-9]{32}",items[0].get("checksum","")):
        raise ValueError("no unique versioned file with published checksum")
    return {k:items[0].get(k) for k in ("key","id","size","checksum")}
def run(index):
    record,archive,member=TARGETS[index]
    m=file_meta(record,archive)
    a=probe_once(record,archive,member);b=probe_once(record,archive,member)
    transfer=a.pop("transfer_bytes")+b.pop("transfer_bytes")
    if a!=b or a["archive_bytes"]!=m["size"] or m!=file_meta(record,archive):
        raise ValueError("version metadata or independent prefix reads differ")
    return dict(record=record,archive=archive,nested_member=member,published_file=m,
        repeated_prefix_match=True,total_range_transfer_bytes=transfer,prefix=a,
        whole_archive_checksum_verified=False,outer_member_crc_verified=False,
        recording_extracted=False)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("index",type=int,choices=range(len(TARGETS)));p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    result=run(a.index);a.out.write_text(json.dumps(result,indent=2)+"\n")
    print("AQT_NESTED_PREFIX_PASS",a.index,result["prefix"]["headers"][-1]["name"])
