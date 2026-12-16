"""Use the exact previously hashed 32 MiB prefix, no full recording acquisition."""
import io, pathlib, sys, struct, hashlib, urllib.parse, zipfile, zlib, time
from urllib.error import HTTPError, URLError
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"segmentation_diagnostics"))
from encoding_prefix import records,fields,u32,TARGETS,file_meta,inspect_prefix,RemoteZip,EXPECTED_NAME,EXPECTED_BYTES
CAP=32*1024**2
BUDGET=64*1024**2
EXPECTED_SHA="6f0d32608b5754389215934e09fcfb5fc0c43cedd932baed09f9a005351dd07e"
class RetryZip(RemoteZip):
    def __init__(self,*args,**kwargs):
        self.attempted_bytes=0;self.retries=0
        super().__init__(*args,**kwargs)
    def _request(self,start,end):
        for i in range(3):
            n=end-start+1
            if self.attempted_bytes+n>self.budget:raise ValueError("attempted range budget exceeded")
            self.attempted_bytes+=n
            try:return super()._request(start,end)
            except HTTPError as e:
                if e.code not in (429,500,502,503,504) or i==2:raise
                e.close()
            except (TimeoutError,URLError):
                if i==2:raise
            self.retries+=1;time.sleep(2**i)
def fetch():
    record,archive,member=TARGETS[0];meta=file_meta(record,archive)
    url=f"https://zenodo.org/records/{record}/files/"+urllib.parse.quote(archive,safe="")+"?download=1"
    with RetryZip(url,max_transfer=BUDGET,block_size=1024**2,max_cache=2,inventory_without_validator=True) as remote:
        with zipfile.ZipFile(remote) as z:
            with z.open(z.getinfo(member)) as stream:
                h=inspect_prefix(stream)[-1]
                if (h["name"],h["uncompressed_bytes"],h["method"])!=(EXPECTED_NAME,EXPECTED_BYTES,8):raise ValueError("unexpected member")
                de=zlib.decompressobj(-15);out=bytearray()
                while len(out)<CAP and not de.eof:
                    part=stream.read(256*1024)
                    if not part:break
                    out.extend(de.decompress(part,CAP-len(out)))
                data=bytes(out)
        metrics=dict(range_transfer_bytes=remote.transferred,attempted_range_bytes=remote.attempted_bytes,retries=remote.retries)
    digest=hashlib.sha256(data).hexdigest()
    if len(data)!=CAP or digest!=EXPECTED_SHA or meta!=file_meta(record,archive):raise ValueError("previously observed prefix or metadata mismatch")
    return data,dict(metrics,prefix_sha256=digest,prefix_bytes=len(data),source_record=record,whole_member_verified=False,whole_archive_verified=False)
def parse_message(d):
    f=io.BytesIO(d)
    seq,sec,nsec=struct.unpack("<III",f.read(12))
    if nsec>=10**9 or sec==0:raise ValueError("invalid header timestamp")
    def string():
        n=u32(f.read(4))
        if n>65536:raise ValueError("ROS string too long")
        b=f.read(n)
        if len(b)!=n:raise ValueError("truncated string")
        return b.decode("utf8")
    frame=string();fmt=string();n=u32(f.read(4))
    payload=f.read(n)
    if len(payload)!=n or f.read(1):raise ValueError("payload length mismatch")
    return dict(seq=seq,time_ns=sec*10**9+nsec,frame_id=frame,format=fmt,payload=payload)
def pairs(data):
    magic=b"#ROSBAG V2.0\n"
    if not data.startswith(magic):raise ValueError("bad bag magic")
    con={};streams={"left":[],"right":[]}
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
                if kind!="sensor_msgs/CompressedImage":continue
                for side in streams:
                    if topic==f"/stereo_ch3/{side}/image_raw/compressed":
                        streams[side].append(parse_message(d))
            elif op==b"\x05" and allow_chunk:
                if h.get(b"compression")!=b"none":raise ValueError("unsupported chunk compression")
                if u32(h[b"size"])!=len(d):raise ValueError("chunk size mismatch")
                visit(records(d),False)
    visit(records(data[len(magic):]),True)
    l,r=streams["left"],streams["right"]
    if len(l)<7 or len(r)<7:raise ValueError("expected at least seven complete images per view")
    if any(b["time_ns"]<=a["time_ns"] for s in (l,r) for a,b in zip(s,s[1:])):raise ValueError("nonmonotonic headers")
    candidates=sorted((abs(a["time_ns"]-b["time_ns"]),i,j) for i,a in enumerate(l) for j,b in enumerate(r))
    found={};used=set()
    for delta,i,j in candidates:
        if delta>20_000_000:break
        if i not in found and j not in used:found[i]=(j,delta);used.add(j)
    # First six left ordinals, not original 0,5,...25 pilot.
    result=[]
    for i in range(6):
        if i not in found:raise ValueError("missing planned prefix pair")
        j,delta=found[i]
        result.append((i,j,delta/1e6,l[i],r[j]))
    return result,dict(left_messages=len(l),right_messages=len(r))
