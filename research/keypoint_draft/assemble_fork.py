"""Assemble two manual-reference reviewers x two views into the existing fork-chord audit.
No automatic identity matching, independent review authentication or reference certification.
"""
import argparse,json,math,pathlib,sys
from import_review import require,ident,sha,load,digest,save,POINTS,VERSION
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"physical_validation"))
from landmark_audit import evaluate

def assemble(bundles,calibration,calibration_hash,reference):
    require(len(bundles)==4,"exactly two reviewers and two camera snapshots")
    scope=reference.get("evidence_scope")
    require(scope in ("synthetic_fixture","prospective_reviewed_data"),"invalid evidence scope")
    require(reference.get("endpoint")=="straight_snout_to_fork_chord","only explicitly matched fork chord is supported")
    require(reference.get("frozen_before_reference_review") is True,"freeze frame plan before reference review")
    require(reference.get("reference_type") in ("independent_manual_chord","expert_stereo_chord"),"invalid reference type")
    require(calibration.get("coordinate_system")=="rectified_pixel_centers","rectified projection required")
    require(sha(calibration_hash),"invalid calibration hash")
    index={};reviewers=set();images={}
    for b in bundles:
        require(b.get("schema_version")==1 and b.get("upstream_version")==VERSION,"unsupported snapshot")
        require(b.get("evidence_scope")==scope and b.get("calibration_sha256")==calibration_hash and b.get("coordinate_system")==calibration["coordinate_system"],"scope or calibration mismatch")
        require(b.get("review_mode")=="manual_reference" and b.get("blinded_to_reference_and_prediction_declared") is True,"AI-assisted or unblinded annotation cannot be independent reference input")
        reviewer=b.get("reviewer_id");require(ident(reviewer),"reviewer ID required");reviewers.add(reviewer)
        rows=b["rows"];require(rows and len(rows)==len(POINTS)*b["planned_frames"],"incomplete planned frame ledger")
        cameras={r["camera"] for r in rows};require(len(cameras)==1 and cameras<= {"left","right"},"one camera per project required")
        cam=next(iter(cameras));require((reviewer,cam) not in index,"duplicate reviewer-camera project")
        grouped={}
        for r in rows:
            require(r.get("reviewer_id")==reviewer and r.get("review_mode")=="manual_reference","row provenance mismatch")
            key=tuple(r[k] for k in ("session_id","specimen_id","frame_id"))
            require(all(ident(k) for k in key),"invalid scope")
            require(sha(r.get("image_sha256")) and type(r.get("time_ns")) is int and r["time_ns"]>=0,"invalid source provenance")
            require((r.get("width"),r.get("height"))==(calibration["width"],calibration["height"]),"calibration dimensions mismatch")
            provenance=(r["image"],r["image_sha256"],r["time_ns"],r["width"],r["height"])
            imagekey=(*key,cam)
            require(imagekey not in images or images[imagekey]==provenance,"reviewers disagree about source image or time")
            images[imagekey]=provenance
            points=grouped.setdefault(key,{})
            name=r["keypoint_id"];require(name in POINTS and name not in points,"invalid or duplicate point")
            require(type(r.get("observed")) is bool,"explicit observation flag required")
            if r["observed"]:
                require(r.get("reviewed") is True and r.get("valid") is True and r.get("visibility")=="visible","unreviewed or inferred point flagged observed")
                u,v=r.get("u_px"),r.get("v_px")
                require(all(type(x) in (int,float) and math.isfinite(x) for x in (u,v)) and 0<=u<calibration["width"] and 0<=v<calibration["height"],"invalid observed pixels")
            else:require(r.get("u_px") is None and r.get("v_px") is None,"unobserved coordinates must be absent")
            points[name]=r
        require(len(grouped)==b["planned_frames"] and all(set(p)==set(POINTS) for p in grouped.values()),"incomplete landmark grid")
        index[reviewer,cam]=grouped
    require(len(reviewers)==2 and set(index)=={(r,c) for r in reviewers for c in ("left","right")},"two distinct reviewer IDs required")
    keys=set(next(iter(index.values())))
    require(all(set(g)==keys for g in index.values()),"paired frame plans differ")
    require(len({v[1] for v in images.values()})==len(images),"reused source image across camera/frame identities")
    refs=reference["specimens"]
    require(isinstance(refs,list) and refs,"reference specimens required")
    lookup={r["specimen_id"]:r["reference"] for r in refs}
    require(len(lookup)==len(refs) and set(lookup)=={k[1] for k in keys},"specimen reference coverage differs from plan")
    specimens={s:{"specimen_id":s,"reference":ref,"frames":[]} for s,ref in lookup.items()}
    for key in sorted(keys):
        left,right=(images[(*key,c)] for c in ("left","right"))
        reviews=[]
        for reviewer in sorted(reviewers):
            points=[[index[reviewer,cam][key][name] for cam in ("left","right")] for name in ("snout_tip","caudal_fork")]
            reviews.append(dict(reviewer_id=reviewer,blinded_to_reference_and_prediction=True,
                observed=all(p["observed"] for pair in points for p in pair),
                uv=[[[p["u_px"],p["v_px"]] for p in pair] for pair in points]))
        specimens[key[1]]["frames"].append(dict(frame_id=json.dumps([key[0],key[2]],separators=(",",":")),
            left_sha256=left[1],right_sha256=right[1],skew_ms=abs(left[2]-right[2])/1e6,reviews=reviews))
    obj=dict(schema_version=1,evidence_scope=scope,endpoint=reference["endpoint"],reference_type=reference["reference_type"],
        frozen_before_reference_review=True,calibration={**calibration,"calibration_sha256":calibration_hash},specimens=list(specimens.values()))
    # Existing AQT audit validates geometry, observation gates and matched reference semantics.
    result=evaluate(obj)
    result["review_independence_authenticated"]=False
    result["source_snapshot_count"]=4
    return obj,result
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("calibration",type=pathlib.Path);p.add_argument("reference",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);p.add_argument("reviews",nargs=4,type=pathlib.Path);a=p.parse_args()
    obj,result=assemble([load(x) for x in a.reviews],load(a.calibration),digest(a.calibration),load(a.reference))
    a.out.mkdir(parents=True,exist_ok=False);save(a.out/"audit-input.json",obj);save(a.out/"audit-result.json",result)
    print("AQT_KEYPOINT_DRAFT_PAIRED_AUDIT",result["planned_specimens"],result["estimated_specimens"])
