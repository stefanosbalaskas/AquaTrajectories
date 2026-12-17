"""Locate preselected unused fish in nested archives under strict acquisition caps.
Metadata/header discovery only; no recording extraction or physical validation."""
import argparse,io,json,pathlib,sys,time,urllib.parse,zipfile
from urllib.error import HTTPError,URLError
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"remote_zip"))
import nested_prefix as n
sys.path.insert(0,str(ROOT/"bayer_recovery"))
from prefix_frames import RetryZip
CAP=16*1024**2
SCAN_CAP=8*1024**2
TARGETS=[
    ("Fish 1",19476620,"PART_2.zip","PART_2/DATASET_A/2024_11_28/single_fish.zip","stereo_camera_images_2024-11-28-13-08-34_0_compressed.bag"),
    ("Fish 3",19476620,"PART_2.zip","PART_2/DATASET_A/2025_05_08/single_fish.zip","stereo_camera_images_2025-05-08-11-20-39_3_compressed.bag")
]
class Slice(io.RawIOBase):
    def __init__(self,parent,offset,size):
        super().__init__();self.parent=parent;self.offset=offset;self.size=size;self.pos=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.pos
    def seek(self,offset,whence=0):
        pos=offset if whence==0 else self.pos+offset if whence==1 else self.size+offset if whence==2 else -1
        if pos<0:raise ValueError("invalid slice seek")
        self.pos=pos;return pos
    def read(self,count=-1):
        remain=max(0,self.size-self.pos)
        count=remain if count is None or count<0 else min(count,remain)
        if count>CAP:raise ValueError("slice read budget")
        self.parent.seek(self.offset+self.pos)
        b=self.parent.read(count)
        if len(b)!=count:raise ValueError("short stored ZIP slice")
        self.pos+=count;return b
def safe(path):
    p=pathlib.PurePosixPath(path)
    return not p.is_absolute() and ".." not in p.parts and "\\" not in path
def central(z,target):
    names=set();matches=[];bags=0
    for v in z.infolist():
        if not safe(v.filename) or v.filename in names:raise ValueError("unsafe or duplicate nested path")
        names.add(v.filename)
        if v.filename.lower().endswith(".bag"):bags+=1
        if not v.is_dir() and pathlib.PurePosixPath(v.filename).name==target:matches.append(v)
    if len(matches)!=1:return {"status":"not_unique_in_central_directory","matching_members":len(matches),"bag_members":bags}
    v=matches[0]
    if v.flag_bits&1:raise ValueError("encrypted target")
    return {"status":"located_in_central_directory","member":v.filename,"matching_members":1,"bag_members":bags,"compressed_bytes":v.compress_size,"uncompressed_bytes":v.file_size,"crc32":f"{v.CRC:08x}","method":v.compress_type}
def sequential(stream,target):
    consumed=0;headers=[]
    for _ in range(128):
        h=n.local_header(stream);consumed+=h["header_bytes"];headers.append(h["name"])
        if consumed>SCAN_CAP:raise ValueError("nested scan budget")
        if pathlib.PurePosixPath(h["name"]).name==target:
            return dict(status="located_in_prefix_only",member=h["name"],header=h,headers_seen=headers,scan_bytes=consumed,uniqueness_verified=False)
        if h["data_descriptor"]:return dict(status="blocked_data_descriptor",headers_seen=headers,scan_bytes=consumed)
        size=h["compressed_bytes"]
        if size>SCAN_CAP-consumed:return dict(status="blocked_prior_member_exceeds_scan_cap",headers_seen=headers,scan_bytes=consumed,next_member_compressed_bytes=size)
        while size:
            k=min(65536,size);n.read_exact(stream,k);consumed+=k;size-=k
    return dict(status="blocked_header_count",headers_seen=headers,scan_bytes=consumed)
def locate(remote,outer,target):
    with zipfile.ZipFile(remote) as z:
        info=z.getinfo(outer)
        if info.flag_bits&1:raise ValueError("encrypted outer member")
        if info.compress_type==zipfile.ZIP_STORED:
            remote.seek(info.header_offset);h=n.local_header(remote)
            if h["name"]!=outer or h["method"]!=0 or info.compress_size!=info.file_size:raise ValueError("stored outer member mismatch")
            offset=info.header_offset+h["header_bytes"]
            if offset+info.file_size>remote.seek(0,2):raise ValueError("stored member exceeds source")
            with zipfile.ZipFile(Slice(remote,offset,info.file_size)) as inner:result=central(inner,target)
        else:
            with z.open(info) as stream:result=sequential(stream,target)
        result.update(outer_method=info.compress_type,outer_compressed_bytes=info.compress_size,outer_uncompressed_bytes=info.file_size)
        return result
def metadata(read,record):
    for i in range(3):
        try:return read(record)
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or i==2:raise
            e.close()
        except (TimeoutError,URLError):
            if i==2:raise
        time.sleep(2**i)
def run(out):
    original=n.record_meta;n.record_meta=lambda record:metadata(original,record)
    rows=[]
    # metadata() must call the original, not its patched alias.
    try:
        for fish,record,archive,outer,target in TARGETS:
            row=dict(physical_id=fish,record=record,archive=archive,nested_member=outer,expected_basename=target)
            try:
                before=n.file_meta(record,archive)
                url=f"https://zenodo.org/records/{record}/files/"+urllib.parse.quote(archive,safe="")+"?download=1"
                with RetryZip(url,max_transfer=CAP,block_size=256*1024,max_cache=2,inventory_without_validator=True) as remote:
                    try:
                        if remote.length!=before["size"]:raise ValueError("archive size differs from published metadata")
                        row.update(locate(remote,outer,target))
                    finally:row.update(attempted_range_bytes=remote.attempted_bytes,range_transfer_bytes=remote.transferred,retries=remote.retries)
                if n.file_meta(record,archive)!=before:raise ValueError("source version changed")
                row["published_file"]=before;row["version_metadata_rechecked"]=True
            except Exception as e:row.update(status="blocked",error_type=type(e).__name__,reason=str(e))
            row.update(whole_archive_verified=False,outer_member_crc_verified=False,recording_extracted=False,physical_accuracy_verified=False)
            rows.append(row);out.write_text(json.dumps({"targets":rows,"range_cap_per_target":CAP,"sequential_scan_cap":SCAN_CAP},indent=2)+"\n")
            print("AQT_HOLDOUT_MEMBER",fish,row["status"],flush=True)
    finally:n.record_meta=original
def selftest():
    inner=io.BytesIO()
    with zipfile.ZipFile(inner,"w",compression=zipfile.ZIP_STORED) as z:
        z.writestr("a/first.bag",b"x"*20);z.writestr("a/selected.bag",b"1234")
    for mode in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
        outer=io.BytesIO()
        with zipfile.ZipFile(outer,"w",compression=mode) as z:z.writestr("nested.zip",inner.getvalue())
        r=locate(outer,"nested.zip","selected.bag")
        assert r["status"]==("located_in_central_directory" if mode==0 else "located_in_prefix_only") and r["member"]=="a/selected.bag"
        if mode==0:assert locate(outer,"nested.zip","missing.bag")["status"]=="not_unique_in_central_directory"
    print("AQT_HOLDOUT_LOCATOR_SELFTEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",nargs="?",type=pathlib.Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:selftest()
    else:
        a.out.parent.mkdir(parents=True,exist_ok=True)
        run(a.out)
