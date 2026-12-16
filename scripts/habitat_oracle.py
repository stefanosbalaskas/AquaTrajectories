"""Independent stdlib fixture producer and known-answer verifier.
No network, no external reconstruction engine, no empirical accuracy claims.
"""
import base64
import csv
import hashlib
import json
import math
import pathlib
import re
import struct
import sys
import xml.etree.ElementTree as ET

SCENE = [(0.,0.,2.),(1.,0.,2.),(0.,1.,2.)]
TRACK = [(0.,0.,2.),(.5,0.,2.),(4.,0.,2.),(.5,0.,2.),(0.,0.,2.),(0.,0.,-1.)]
OBSERVED = [True,True,True,False,True,True]
TIMES = [0,1,2,3,7,8]

def prepare(root):
    root.mkdir(parents=True,exist_ok=True)
    p=root/"fixture";p.mkdir()
    (p/"cameras.txt").write_text("1 PINHOLE 100 80 40 40 50 40\n",encoding="ascii")
    (p/"images.txt").write_text("1 1 0 0 0 0 0 0 1 synthetic.png\n50 40 1\n",encoding="ascii")
    (p/"points3D.txt").write_text("1 0 0 2 10 20 30 .1 1 0\n2 1 0 2 255 0 0 .2\n3 0 1 2 0 255 0 0\n",encoding="ascii")
    header="ply\nformat {} 1.0\nelement vertex 3\nproperty float x\nproperty uchar red\nproperty double y\nproperty float z\nend_header\n"
    (p/"scene.ply").write_text(header.format("ascii")+"".join(f"{x} 255 {y} {z}\n" for x,y,z in SCENE),encoding="ascii")
    b=root/"binary_fixture";b.mkdir()
    pid=9007199254740997
    (b/"cameras.bin").write_bytes(struct.pack("<QIiQQ4d",1,1,1,100,80,40,40,50,40))
    (b/"images.bin").write_bytes(struct.pack("<QI7dI",1,1,1,0,0,0,0,0,0,1)
        +b"synthetic.png\0"+struct.pack("<QddQ",1,50,40,pid))
    (b/"points3D.bin").write_bytes(struct.pack("<QQdddBBBdQII",1,pid,0,0,2,10,20,30,.1,1,1,0))
    for endian,label in [("<","le"),(">","be")]:
        fmt="binary_little_endian" if endian=="<" else "binary_big_endian"
        (p/f"scene_{label}.ply").write_bytes(header.format(fmt).encode("ascii")+
            b"".join(struct.pack(endian+"fBdf",x,255,y,z) for x,y,z in SCENE))

def rows(root,name):
    with (root/name).open(newline="",encoding="utf-8") as f: return list(csv.DictReader(f))

def near(a,b):
    if not math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-9):
        raise AssertionError((a,b))

def xyz(row):
    return [float(row[k]) for k in ("x","y","z")]

def metric(p):
    x,y,z=p
    return (10-2*y,-5+2*x,3+2*z)

def verify(root):
    checks=0
    def equal(a,b):
        nonlocal checks
        assert a==b,(a,b)
        checks+=1
    def close(a,b):
        nonlocal checks
        near(a,b);checks+=1
    binary=rows(root,"binary_model_points.csv")
    equal(len(binary),1)
    equal(binary[0]["point_id"],"9007199254740997")
    for a,b in zip(xyz(binary[0]),(0,0,2)):close(a,b)
    manifest=json.loads((root/"converted"/"conversion_manifest.json").read_text())
    equal(manifest["counts"],{"cameras":1,"images":1,"points":1,"observations":1,"track_references":1})
    geom=root/"converted_geometry"
    gm=json.loads((geom/"conversion_manifest.json").read_text())
    equal(gm["geometry_only"],True)
    equal(gm["observation_rows_retained"],False)
    equal(gm["point_track_references_retained"],False)
    equal(gm["counts"],manifest["counts"])
    equal(gm["source_sha256"],manifest["source_sha256"])
    equal((geom/"images.txt").read_text().splitlines()[1],"")
    equal(len((geom/"points3D.txt").read_text().split()),8)
    equal((geom/"points3D.txt").read_text().split()[0],"9007199254740997")
    for name,value in gm["output_sha256"].items():
        equal(hashlib.sha256((geom/name).read_bytes()).hexdigest(),value)
    for name,value in manifest["source_sha256"].items():
        equal(hashlib.sha256((root/"binary_fixture"/name).read_bytes()).hexdigest(),value)
    for name,value in manifest["output_sha256"].items():
        equal(hashlib.sha256((root/"converted"/name).read_bytes()).hexdigest(),value)
    for name in ("scene_le.ply.csv","scene_be.ply.csv"):
        rr=rows(root,name);equal(len(rr),3)
        for actual,expected in zip(rr,SCENE):
            for a,b in zip(xyz(actual),expected):close(a,b)
    for rr,p in zip(rows(root,"scene_points.csv"),SCENE):
        for a,b in zip(xyz(rr),metric(p)):close(a,b)
    for rr in rows(root,"registration.csv"):close(rr["error"],0)
    distances=[min(math.dist(metric(p),metric(q)) for q in SCENE) if ok else None
               for p,ok in zip(TRACK,OBSERVED)]
    pr=rows(root,"proximity.csv");equal(len(pr),6)
    for i,(r,d) in enumerate(zip(pr,distances)):
        equal(int(r["source_row"]),i+1)
        if d is None:equal(r["distance_to_sampled_point"],"")
        else:close(r["distance_to_sampled_point"],d)
    ss=rows(root,"summary.csv")[0]
    equal(int(ss["n_observed_xyz"]),sum(OBSERVED))
    close(ss["sample_fraction_near"],sum(d<=1.01 for d in distances if d is not None)/sum(OBSERVED))
    pairs=[i for i in range(5) if OBSERVED[i] and OBSERVED[i+1] and TIMES[i+1]-TIMES[i]<=1.1]
    supported=sum(TIMES[i+1]-TIMES[i] for i in pairs)
    both=sum(TIMES[i+1]-TIMES[i] for i in pairs if distances[i]<=1.01 and distances[i+1]<=1.01)
    close(ss["supported_interval_s"],supported);close(ss["both_endpoints_near_s"],both)
    close(ss["fraction_supported_interval_both_endpoints_near"],both/supported)
    for r,p,ok in zip(rows(root,"projection.csv"),TRACK,OBSERVED):
        x,y,z=p
        if not ok or z<=0:
            equal(r["u"],"");equal(r["v"],"");equal(r["in_frame"],"FALSE")
        else:
            u=40*x/z+50;v=40*y/z+40
            close(r["u"],u);close(r["v"],v)
            equal(r["in_frame"],"TRUE" if 0<=u<100 and 0<=v<80 else "FALSE")
    html=(root/"view.html").read_text(encoding="utf-8")
    payload=json.loads(re.search(r'id="payload">([^<]+)</script>',html).group(1))
    equal([len(x) for x in payload["paths"]],[3,2])
    equal(payload["scene_displayed"],3)
    for actual,expected in zip(payload["scene"],SCENE):
        for a,b in zip(actual,metric(expected)):close(a,b)
    expected_paths=[[metric(p) for p in TRACK[:3]],[metric(p) for p in TRACK[4:]]]
    for actual,expected in zip(payload["paths"],expected_paths):
        for point,truth in zip(actual,expected):
            for a,b in zip(point,truth):close(a,b)
    svg=ET.parse(root/"overlay.svg").getroot()
    dots=svg.findall("{http://www.w3.org/2000/svg}circle");equal(len(dots),1)
    close(dots[0].attrib["cx"],60);close(dots[0].attrib["cy"],40)
    embedded=svg.find("{http://www.w3.org/2000/svg}image").attrib["{http://www.w3.org/1999/xlink}href"]
    equal(embedded.startswith("data:image/png;base64,"),True)
    equal(base64.b64decode(embedded.split(",",1)[1],validate=True),(root/"synthetic.png").read_bytes())
    for r in rows(root,"SHA256.csv"):
        equal(hashlib.sha256((root/r["file"]).read_bytes()).hexdigest(),r["sha256"])
    print(f"AQT_HABITAT_INDEPENDENT_ORACLE_PASS {checks} assertions")
    (root/"oracle_result.json").write_text(json.dumps({"assertions":checks,"status":"PASS","empirical_validation":False},indent=2)+"\n")

if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1] not in ("prepare","verify"):
        raise SystemExit("usage: habitat_oracle.py prepare|verify OUTPUT_DIR")
    (prepare if sys.argv[1]=="prepare" else verify)(pathlib.Path(sys.argv[2]))
