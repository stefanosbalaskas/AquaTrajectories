"""Inspect the smaller published BezierFusion archive via bounded HTTP ranges."""
import argparse,hashlib,json,pathlib,re,sys,urllib.parse,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"bayer_recovery"))
from prefix_frames import RetryZip
from external_metadata import read,SOURCES
FILE_ID="c012cb8e-0ee5-427f-963b-e9cbb48a893f"
EXPECTED_SIZE=226281366
EXPECTED_SHA="e0142f1093ba72d1fa34ce1a72aa4df88ef9467b0272ff45e79c0e528808cae1"
CAP=16*1024**2
def source():
    data,_=read(SOURCES[0][1])
    items=json.loads(data)
    matches=[x for x in items if x.get("id")==FILE_ID]
    if len(matches)!=1:raise ValueError("published file identity mismatch")
    x=matches[0];d=x["content_details"]
    if x["filename"]!="dataset2.zip" or int(x["size"])!=EXPECTED_SIZE or d["sha256_hash"]!=EXPECTED_SHA:raise ValueError("published file metadata mismatch")
    url=d.get("download_url") or x.get("download_url")
    if not isinstance(url,str) or urllib.parse.urlsplit(url).scheme!="https":raise ValueError("missing HTTPS publisher download URL")
    return url,hashlib.sha256(data).hexdigest()
def inventory(remote):
    with zipfile.ZipFile(remote) as z:
        names=set();rows=[];candidates=[]
        for x in z.infolist():
            p=pathlib.PurePosixPath(x.filename)
            if p.is_absolute() or ".." in p.parts or "\\" in x.filename or x.filename in names:raise ValueError("unsafe or duplicate archive path")
            names.add(x.filename)
            if x.is_dir():continue
            row=dict(path=x.filename,bytes=x.file_size,compressed_bytes=x.compress_size,crc32=f"{x.CRC:08x}",method=x.compress_type)
            rows.append(row)
            if x.flag_bits&1 or x.file_size>128*1024:continue
            if p.suffix.lower() in (".txt",".csv",".json",".yaml",".yml",".xml",".cal",".md") and x.file_size>0:candidates.append(x)
        # Prioritize actual calibration, measurements and documentation. Then first
        # three test label files, selected lexicographically, never by results.
        special=[x for x in candidates if re.search(r"calib|intrinsic|extrinsic|ground.?truth|measurement|readme|length",x.filename,re.I)]
        labels=[x for x in candidates if "label" in x.filename.lower() and "test" in x.filename.lower()]
        sample=[];seen=set()
        for x in sorted(special,key=lambda x:x.filename)[:5]+sorted(labels,key=lambda x:x.filename)[:3]:
            if x.filename in seen:continue
            seen.add(x.filename)
            with z.open(x) as f:b=f.read(128*1024+1)
            if len(b)!=x.file_size or len(b)>128*1024:raise ValueError("sample size mismatch")
            # No annotation contents are redistributed: record format/shape and hash.
            s=b.decode("utf8",errors="replace");lines=s.splitlines()
            counts=sorted(set(len(l.split()) for l in lines if l.strip()))[:20]
            sample.append(dict(path=x.filename,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),line_count=len(lines),whitespace_field_counts=counts,member_crc_verified=True))
        return dict(member_count=len(rows),members=rows,sampled_metadata=sample)
def run(out):
    result=dict(dataset_doi="10.17632/b249zyfswk.1",file_id=FILE_ID,filename="dataset2.zip",published_size=EXPECTED_SIZE,published_sha256=EXPECTED_SHA,
        whole_file_sha256_verified=False,raw_media_retained=False,physical_accuracy_verified=False,range_cap=CAP)
    try:
        url,before=source()
        with RetryZip(url,max_transfer=CAP,block_size=256*1024,max_cache=8,inventory_without_validator=True) as remote:
            try:
                if remote.length!=EXPECTED_SIZE:raise ValueError("file length mismatch")
                result.update(inventory(remote),status="inventory_completed",validator=remote.validator)
            finally:result.update(attempted_range_bytes=remote.attempted_bytes,range_transfer_bytes=remote.transferred,retries=remote.retries)
        _,after=source()
        result.update(publisher_identity_rechecked=True,metadata_response_same=before==after)
    except Exception as e:
        result.update(status="blocked",error_type=type(e).__name__,reason=str(e))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_BEZIER_INVENTORY",result["status"],"members",result.get("member_count"),"samples",len(result.get("sampled_metadata",[])),flush=True)
def selftest():
    import io
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",compression=8) as z:
        z.writestr("test/labels/a.txt","1 2 3\n");z.writestr("test/images/a.jpg",b"fixture");z.writestr("calibration.yaml","f: 640\n")
    r=inventory(b)
    assert r["member_count"]==3 and len(r["sampled_metadata"])==2 and all(x["member_crc_verified"] for x in r["sampled_metadata"])
    print("AQT_BEZIER_INVENTORY_SELFTEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",nargs="?",type=pathlib.Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:selftest()
    else:run(a.out)
