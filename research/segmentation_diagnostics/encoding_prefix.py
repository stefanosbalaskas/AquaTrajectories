"""Bounded ROS1 prefix encoding discovery; does not claim whole-member integrity."""
import argparse, hashlib, io, json, pathlib, struct, sys, urllib.parse, zipfile, zlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"remote_zip"))
from nested_prefix import TARGETS,file_meta,inspect_prefix
from range_inventory import RemoteZip
from selective_bag_intake import EXPECTED_NAME,EXPECTED_BYTES
CAP=32*1024**2
TRANSFER_CAP=64*1024**2
def u32(b):return struct.unpack("<I",b)[0]
def fields(data):
    f=io.BytesIO(data);out={}
    while f.tell()<len(data):
        n=f.read(4)
        if len(n)!=4:raise ValueError("truncated field length")
        v=f.read(u32(n))
        if len(v)!=u32(n) or b"=" not in v:raise ValueError("malformed field")
        k,val=v.split(b"=",1)
        if k in out:raise ValueError("duplicate field")
        out[k]=val
    return out
def records(data):
    f=io.BytesIO(data)
    while f.tell()<len(data):
        n=f.read(4)
        if len(n)!=4:return
        n=u32(n)
        if n>1024**2:raise ValueError("record header exceeds cap")
        h=f.read(n);s=f.read(4)
        if len(h)!=n or len(s)!=4:return
        size=u32(s)
        if size>len(data)-f.tell():return
        yield fields(h),f.read(size)
def msg_format(data):
    f=io.BytesIO(data)
    if len(f.read(12))!=12:raise ValueError("truncated message header")
    def string():
        n=f.read(4)
        if len(n)!=4:raise ValueError("truncated ROS string length")
        n=u32(n)
        if n>65536:raise ValueError("ROS string exceeds cap")
        raw=f.read(n)
        if len(raw)!=n:raise ValueError("truncated ROS string")
        return raw.decode("utf8")
    frame_id=string();fmt=string()
    n=f.read(4)
    if len(n)!=4 or u32(n)!=len(data)-f.tell():raise ValueError("message payload length mismatch")
    return fmt,frame_id,u32(n)
def scan(data):
    magic=b"#ROSBAG V2.0\n"
    if not data.startswith(magic):raise ValueError("unexpected bag version")
    con={};observations=[];unsupported=[]
    def visit(recs,allow_chunk):
        for h,d in recs:
            op=h.get(b"op")
            if op==b"\x07":
                c=u32(h[b"conn"]);meta=fields(d)
                con[c]=(h[b"topic"].decode(),meta.get(b"type",b"").decode())
            elif op==b"\x02":
                c=u32(h[b"conn"])
                if c not in con:continue
                topic,kind=con[c]
                if kind=="sensor_msgs/CompressedImage" and ("left" in topic or "right" in topic):
                    fmt,frame_id,n=msg_format(d)
                    if sum(x["topic"]==topic for x in observations)<10:
                        observations.append(dict(topic=topic,format=fmt,frame_id=frame_id,payload_bytes=n))
            elif op==b"\x05" and allow_chunk:
                method=h.get(b"compression",b"").decode()
                if method!="none":
                    unsupported.append(method);continue
                if u32(h[b"size"])!=len(d):raise ValueError("chunk size mismatch")
                visit(records(d),False)
    visit(records(data[len(magic):]),True)
    return dict(observations=observations,unsupported_chunk_compression=unsupported,
                topics_with_formats=sorted({x["topic"] for x in observations}))
def read_prefix():
    record,archive,member=TARGETS[0];meta=file_meta(record,archive)
    url=f"https://zenodo.org/records/{record}/files/"+urllib.parse.quote(archive,safe="")+"?download=1"
    with RemoteZip(url,max_transfer=TRANSFER_CAP,block_size=1024**2,max_cache=2,inventory_without_validator=True) as remote:
        with zipfile.ZipFile(remote) as z:
            with z.open(z.getinfo(member)) as stream:
                h=inspect_prefix(stream)[-1]
                if h["name"]!=EXPECTED_NAME or h["uncompressed_bytes"]!=EXPECTED_BYTES or h["method"]!=8:raise ValueError("unexpected source member")
                de=zlib.decompressobj(-15);out=bytearray()
                while len(out)<CAP and not de.eof:
                    part=stream.read(256*1024)
                    if not part:break
                    out.extend(de.decompress(part,CAP-len(out)))
                data=bytes(out)
        transfer=remote.transferred
    if meta!=file_meta(record,archive):raise ValueError("source version metadata changed")
    result=scan(data)
    result.update(source_record=record,prefix_bytes=len(data),range_transfer_bytes=transfer,prefix_sha256=hashlib.sha256(data).hexdigest(),
                  complete_member_verified=False,whole_archive_checksum_verified=False,raw_data_retained=False)
    return result
def selftest():
    pack=lambda n:struct.pack("<I",n)
    st=lambda x:pack(len(x))+x
    fs=lambda d:b"".join(st(k+b"="+v) for k,v in d.items())
    rec=lambda h,d:st(fs(h))+st(d)
    m=pack(1)+pack(2)+pack(3)+st(b"cam")+st(b"bayer_rggb8; jpeg compressed")+st(b"abc")
    c=rec({b"op":b"\x07",b"conn":pack(1),b"topic":b"/left"},fs({b"type":b"sensor_msgs/CompressedImage"}))
    v=rec({b"op":b"\x02",b"conn":pack(1)},m)
    b=b"#ROSBAG V2.0\n"+rec({b"op":b"\x05",b"compression":b"none",b"size":pack(len(c+v))},c+v)
    a=scan(b);assert a["observations"][0]["format"]=="bayer_rggb8; jpeg compressed"
    assert scan(b[:-1])["observations"]==[]
    print("AQT_ENCODING_PREFIX_SELFTEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",nargs="?",type=pathlib.Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:selftest()
    else:
        r=read_prefix();a.out.write_text(json.dumps(r,indent=2)+"\n")
        print("AQT_ENCODING_PREFIX",json.dumps(r))
