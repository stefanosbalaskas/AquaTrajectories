"""Independent field-workflow integration checks using known-truth fixtures."""
import csv
import hashlib
import json
import math
import pathlib
import sys

def write_csv(path,header,rows):
    with path.open("w",encoding="utf-8",newline="") as stream:
        w=csv.writer(stream);w.writerow(header);w.writerows(rows)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def metric(p):
    x,y,z=p
    return (10-2*y,-5+2*x,3+2*z)

def prepare(root):
    p=root/"field_inputs";p.mkdir()
    lm=[(0,0,0),(1,0,0),(0,1,0),(0,0,1),(1,2,3),(-2,1,4),(2,-1,2)]
    header=["landmark_id","role","source_x","source_y","source_z","target_x","target_y","target_z"]
    rows=[(f"{i:03d}","training" if i<4 else "holdout",*x,*metric(x)) for i,x in enumerate(lm)]
    write_csv(p/"landmarks.csv",header,rows)
    rows[-1]=(*rows[-1][:-1],rows[-1][-1]+2)
    write_csv(p/"bad_landmarks.csv",header,rows)
    cfg={"scene_ply":"../fixture/scene.ply","landmarks_csv":"landmarks.csv",
         "tracks_csv":"../tracks.csv","source_frame":"sfm","metric_frame":"metric",
         "metric_units":"m","representation":"surface_sample",
         "reference_basis":"synthetic independently specified transform; not physical truth",
         "max_holdout_rmse":1e-8,"max_holdout_error":1e-8,
         "proximity_threshold":1.01,"max_gap_s":1.1,"allow_proxy":False,"engine":"brute",
         "colmap_directory":"../fixture","image_id":"1",
         "render_png":"../synthetic.png","render_time_s":1,
         "render_tolerance_s":0,"render_session_id":"s"}
    (p/"config.json").write_text(json.dumps(cfg,indent=2),encoding="utf-8")
    cfg["landmarks_csv"]="bad_landmarks.csv"
    (p/"bad_config.json").write_text(json.dumps(cfg,indent=2),encoding="utf-8")

def rows(path):
    with path.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))

def verify(root):
    out=root/"field_output";p=root/"field_inputs"
    m=json.loads((out/"manifest.json").read_text(encoding="utf-8"))
    assert m["registration"]["passed"] is True
    assert m["reference_truth_verified"] is False
    assert m["physical_validation"] is False
    assert m["registration"]["holdout_n"]==3
    assert math.isclose(m["registration"]["scale"],2,abs_tol=1e-10)
    assert m["registration"]["holdout_rmse"]<1e-8
    assert m["viewer"]["path_runs"]==2
    assert m["overlay"]["n_projected"]==1
    assert not (root/"field_rejected").exists()
    inputs={"configuration":p/"config.json","scene_ply":root/"fixture"/"scene.ply",
        "landmarks_csv":p/"landmarks.csv","tracks_csv":root/"tracks.csv",
        "colmap_cameras":root/"fixture"/"cameras.txt",
        "colmap_images":root/"fixture"/"images.txt",
        "colmap_points":root/"fixture"/"points3D.txt",
        "render_png":root/"synthetic.png"}
    assert set(m["source_sha256"])==set(inputs)
    for k,path in inputs.items():assert m["source_sha256"][k]==sha(path)
    assert set(m["output_sha256"])=={x.name for x in out.iterdir() if x.name!="manifest.json"}
    for k,value in m["output_sha256"].items():assert value==sha(out/k)
    assert [r["landmark_id"] for r in rows(out/"registration.csv")]==[f"{i:03d}" for i in range(7)]
    for name in ("summary.csv","proximity.csv","projection.csv"):
        a,b=rows(root/name),rows(out/name)
        assert len(a)==len(b)
        for x,y in zip(a,b):
            assert x.keys()==y.keys()
            for k in x:
                if x[k]==y[k]:continue
                try:assert math.isclose(float(x[k]),float(y[k]),rel_tol=1e-9,abs_tol=1e-9),(k,x[k],y[k])
                except ValueError:raise AssertionError((k,x[k],y[k]))
    print("AQT_HABITAT_FIELD_INTEGRATION_PASS")
if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1] not in ("prepare","verify"):
        raise SystemExit("usage: habitat_field_oracle.py prepare|verify OUTPUT_DIR")
    (prepare if sys.argv[1]=="prepare" else verify)(pathlib.Path(sys.argv[2]))
