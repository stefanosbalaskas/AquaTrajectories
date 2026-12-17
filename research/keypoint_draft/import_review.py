"""Optional Keypoint Draft v0.9.1 project -> AQT reviewed landmark interchange.

Run with editor closed; upstream Project may refresh its own project index.
No model/API invocation. A reviewed frame is not independent ground truth.
"""
import argparse,csv,hashlib,importlib.metadata,json,math,pathlib,re
from keypoint_draft.project import Project
from keypoint_draft.schema import Labels,image_path

VERSION="0.9.1"
UPSTREAM="e1cf2cf0e5926ffb2a15c45ae95759eb334ce46f"
POINTS=("snout_tip","caudal_fork","caudal_tip_dorsal","caudal_tip_ventral","caudal_peduncle")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def ident(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=256
def sha(x):
    return isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) is not None
def digest(path):
    with open(path,"rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(path):
    def unique(pairs):
        d=dict(pairs)
        require(len(d)==len(pairs),"duplicate JSON key")
        return d
    return json.loads(path.read_text(encoding="utf8"),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def save(path,obj):
    with path.open("x",encoding="utf8") as f:json.dump(obj,f,indent=2,allow_nan=False);f.write("\n")
def snapshot(root,manifest):
    require(importlib.metadata.version("keypoint-draft")==VERSION,"unsupported upstream version")
    require(manifest.get("schema_version")==1,"unsupported manifest")
    require(manifest.get("evidence_scope") in ("synthetic_fixture","prospective_reviewed_data"),"explicit evidence scope required")
    require(ident(manifest.get("reviewer_id")),"explicit reviewer ID required")
    require(manifest.get("review_mode") in ("manual_reference","ai_assisted","unspecified"),"explicit review mode required")
    require(type(manifest.get("blinded_to_reference_and_prediction")) is bool,"explicit blinding declaration")
    require(manifest.get("coordinate_system")=="rectified_pixel_centers","this adapter requires pre-rectified, orientation-normalized frames")
    require(sha(manifest.get("calibration_sha256")),"calibration hash required")
    frames=manifest["frames"]
    require(isinstance(frames,list) and frames,"nonempty planned frame list required")
    names=set();keys=set();hashes=set()
    for f in frames:
        require(all(ident(f.get(k)) for k in ("image","session_id","specimen_id","frame_id")),"invalid image or scoped identity")
        require(f.get("camera") in ("left","right") and sha(f.get("image_sha256")),"invalid camera or image hash")
        require(type(f.get("time_ns")) is int and f["time_ns"]>=0,"explicit source-header timestamp in ns required")
        require(type(f.get("width")) is int and type(f.get("height")) is int and min(f["width"],f["height"])>0,"invalid source dimensions")
        key=tuple(f[k] for k in ("session_id","specimen_id","frame_id","camera"))
        require(f["image"] not in names and key not in keys and f["image_sha256"] not in hashes,"duplicate frame or image identity")
        names.add(f["image"]);keys.add(key);hashes.add(f["image_sha256"])
    root=pathlib.Path(root).resolve(strict=True)
    require(root.with_name(root.name+".keypoint-draft").joinpath("project.sqlite3").is_file(),"existing Keypoint Draft project required")
    project=Project(root)
    rows=[]
    # One upstream read transaction; no private DB schema interpretation beyond
    # pinned Project methods and the source digest/model-run ledger.
    with project.transaction() as db:
        cfg=project.config(db)
        require(tuple(p["name"] for p in cfg["keypoints"])==POINTS,"use the pinned fish template with ordered names")
        require(cfg.get("estimate_occluded",False) is False,"disable occluded landmark inference")
        active={r["name"]:r for r in db.execute("SELECT * FROM frames WHERE active")}
        require(set(active)==names,"active project frames differ from frozen manifest")
        runs=db.execute("SELECT COUNT(*) FROM model_runs").fetchone()[0]
        if manifest["review_mode"]=="manual_reference":
            require(runs==0,"manual reference project contains model runs")
        for f in frames:
            row=active[f["image"]];path=image_path(root,f["image"])
            before=digest(path)
            require(before==f["image_sha256"],"source hash differs from manifest")
            view=project._view(db,row,cfg)
            require((view["width"],view["height"])==(f["width"],f["height"]),"source dimensions differ")
            if row["digest"] is not None:require(row["digest"]==before,"source hash differs from project digest")
            require(digest(path)==before,"source changed during snapshot")
            saved=project._saved(db,row["id"],cfg["target"])
            if manifest["review_mode"]=="manual_reference":
                require(not saved or not saved["draft"],"manual reference project contains model draft")
            Labels([project._record(view)],root)
            for name in POINTS:
                p=view["points"][name]
                observed=bool(view["reviewed"] and p.get("valid") is True and p["visibility"]=="visible")
                reason="observed" if observed else "not_reviewed" if not view["reviewed"] else "not_visible_or_invalid"
                rows.append({**f,"keypoint_id":name,"reviewer_id":manifest["reviewer_id"],
                    "review_mode":manifest["review_mode"],"reviewed":view["reviewed"],"revision":view["revision"],
                    "source_frame_idx":view["source_frame_idx"],"visibility":p["visibility"],"valid":p["valid"],
                    "draft_x_px":p["x"],"draft_y_px":p["y"],"u_px":p["x"] if observed else None,
                    "v_px":p["y"] if observed else None,"observed":observed,"reason":reason})
    return dict(schema_version=1,evidence_scope=manifest["evidence_scope"],upstream_version=VERSION,
        expected_upstream_commit=UPSTREAM,upstream_install_commit_authenticated=False,
        coordinate_system=manifest["coordinate_system"],calibration_sha256=manifest["calibration_sha256"],
        reviewer_id=manifest["reviewer_id"],review_mode=manifest["review_mode"],
        blinded_to_reference_and_prediction_declared=manifest["blinded_to_reference_and_prediction"],
        review_independence_authenticated=False,physical_accuracy_verified=False,planned_frames=len(frames),
        observed_landmarks=sum(r["observed"] for r in rows),rows=rows)
def write_bundle(out,result):
    out.mkdir(parents=True,exist_ok=False)
    save(out/"review.json",result)
    with (out/"landmarks.csv").open("x",newline="",encoding="utf8") as f:
        w=csv.DictWriter(f,fieldnames=list(result["rows"][0]));w.writeheader();w.writerows(result["rows"])
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("image_dir",type=pathlib.Path);p.add_argument("manifest",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    result=snapshot(a.image_dir,load(a.manifest));write_bundle(a.out,result)
    print("AQT_KEYPOINT_DRAFT_SNAPSHOT",result["planned_frames"],result["observed_landmarks"])
