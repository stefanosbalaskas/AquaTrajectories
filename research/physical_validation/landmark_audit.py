"""Prospective paired landmark agreement and specimen-level measurement audit.

Only reviewed rectified coordinates; no segmentation-to-anatomy substitution.
Declared reference provenance is not independently authenticated by this code.
"""
import argparse,json,math,pathlib,re
import numpy as np
ENDPOINTS={"straight_snout_to_caudal_tip_chord","straight_snout_to_fork_chord"}
REF_TYPES={"independent_manual_chord","expert_stereo_chord"}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def identifier(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=256
def sha(x):
    return isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) is not None
def geometry(cal):
    require(cal.get("coordinate_system")=="rectified_pixel_centers" and cal.get("projection_units")=="m","explicit rectified metric projection required")
    require(sha(cal.get("calibration_sha256")),"calibration hash required")
    P=np.asarray(cal["P"],float);require(P.shape==(2,3,4) and np.isfinite(P).all(),"invalid projection")
    a,b=P;f=a[0,0]
    require(f>0 and abs(a[1,1]-f)<1e-8 and abs(a[0,1])+abs(a[1,0])<1e-8 and np.allclose(a[2],[0,0,1,0],atol=1e-8,rtol=0) and np.allclose(a[:,:3],b[:,:3],atol=1e-8,rtol=0) and np.allclose(a[:,3],0,atol=1e-8,rtol=0) and np.allclose(b[1:,3],0,atol=1e-8,rtol=0) and b[0,3]<0,"unsupported rectified stereo geometry")
    width,height=cal["width"],cal["height"]
    require(type(width) is int and type(height) is int and min(width,height)>0,"invalid image dimensions")
    return P,width,height
def triangulate(P,uv):
    a,b=P;f=a[0,0];baseline=-b[0,3]/f
    d=uv[:,0,0]-uv[:,1,0]
    require(np.all(d>0),"nonpositive disparity")
    require(np.all(np.abs(uv[:,0,1]-uv[:,1,1])<=1.5),"epipolar disagreement")
    z=f*baseline/d
    require(np.all((z>=.1)&(z<=3.2)),"depth outside declared interval")
    p=np.column_stack(((uv[:,0,0]-a[0,2])*z/f,(uv[:,:,1].mean(1)-a[1,2])*z/f,z))
    rays_a=p;rays_b=p-[baseline,0,0]
    cosine=np.sum(rays_a*rays_b,axis=1)/(np.linalg.norm(rays_a,axis=1)*np.linalg.norm(rays_b,axis=1))
    angle=np.degrees(np.arccos(np.clip(cosine,-1,1)))
    require(np.all(angle>=1),"weak ray geometry")
    h=np.column_stack((p,np.ones(len(p))));projected=np.stack([(h@q.T)[:,:2]/(h@q.T)[:,2:] for q in P],axis=1)
    require(np.max(np.linalg.norm(projected-uv,axis=2))<=1,"reprojection disagreement")
    return p
def review(frame,P,width,height):
    require(sha(frame.get("left_sha256")) and sha(frame.get("right_sha256")),"paired image hashes required")
    require(type(frame.get("skew_ms")) in (int,float) and math.isfinite(frame["skew_ms"]) and 0<=frame["skew_ms"]<=20,"header skew gate")
    reviewers=frame["reviews"]
    require(len(reviewers)==2 and len({r.get("reviewer_id") for r in reviewers})==2 and all(identifier(r.get("reviewer_id")) for r in reviewers),"two distinct reviewers required")
    require(all(r.get("blinded_to_reference_and_prediction") is True for r in reviewers),"blinding declaration required")
    require(all(r.get("observed") is True for r in reviewers),"endpoint not observed by both reviewers")
    # Axis 0: snout and declared tail endpoint; axis 1: left/right; axis 2: u,v.
    uv=np.asarray([r["uv"] for r in reviewers],float)
    require(uv.shape==(2,2,2,2) and np.isfinite(uv).all(),"invalid paired landmarks")
    require(np.all((uv[...,0]>=0)&(uv[...,0]<width)&(uv[...,1]>=0)&(uv[...,1]<height)),"landmark outside image")
    agreement=float(np.max(np.linalg.norm(uv[0]-uv[1],axis=2)))
    require(agreement<=2,"reviewer disagreement exceeds 2 px")
    # Mean after agreement gate, never choose using reference length.
    p=triangulate(P,uv.mean(0))
    length=float(np.linalg.norm(p[0]-p[1])*1000)
    require(length>0,"zero length")
    return length,agreement
def evaluate(obj):
    require(obj.get("schema_version")==1,"unsupported schema")
    require(obj.get("evidence_scope") in ("synthetic_fixture","prospective_reviewed_data"),"explicit evidence scope required")
    require(obj.get("endpoint") in ENDPOINTS,"unsupported endpoint; do not equate chord and anatomical total length")
    require(obj.get("reference_type") in REF_TYPES,"unsupported reference type")
    require(obj.get("frozen_before_reference_review") is True,"freeze protocol before reference review")
    P,w,h=geometry(obj["calibration"]);specimens=obj["specimens"]
    require(isinstance(specimens,list) and len(specimens)>0,"nonempty planned specimens required")
    ids=[s.get("specimen_id") for s in specimens]
    require(all(identifier(x) for x in ids) and len(set(ids))==len(ids),"duplicate or invalid specimen identifiers")
    outputs=[]
    for s in specimens:
        ref=s["reference"];require(ref.get("endpoint")==obj["endpoint"] and ref.get("type")==obj["reference_type"] and ref.get("units")=="mm" and sha(ref.get("source_sha256")),"reference endpoint, type, units or provenance mismatch")
        truth=ref["value"];require(type(truth) in (float,int) and math.isfinite(truth) and truth>0,"invalid reference length")
        frames=s["frames"];require(isinstance(frames,list) and len(frames)>0,"nonempty frozen frame plan required")
        frame_ids=[f.get("frame_id") for f in frames]
        require(all(identifier(x) for x in frame_ids) and len(set(frame_ids))==len(frame_ids),"duplicate or invalid frame IDs")
        # Fail closed on repeated exact image pairs within a specimen.
        image_ids=[(f.get("left_sha256"),f.get("right_sha256")) for f in frames]
        require(len(set(image_ids))==len(image_ids),"reused image pair")
        rows=[]
        for f in frames:
            row={"frame_id":f["frame_id"],"status":"abstained"}
            try:
                length,agreement=review(f,P,w,h)
                row.update(status="accepted",chord_mm=length,reviewer_max_difference_px=agreement)
            except (ValueError,TypeError,KeyError) as e:row["reason"]=str(e)
            rows.append(row)
        values=[r["chord_mm"] for r in rows if r["status"]=="accepted"]
        # At least 3 reviewed frame pairs, not 3 independent specimens.
        estimate=float(np.median(values)) if len(values)>=3 else None
        outputs.append(dict(specimen_id=s["specimen_id"],planned_frames=len(frames),accepted_frames=len(values),frame_acceptance_fraction=len(values)/len(frames),median_chord_mm=estimate,reference_mm=truth,error_mm=None if estimate is None else estimate-truth,frames=rows))
    errors=np.asarray([s["error_mm"] for s in outputs if s["error_mm"] is not None],float)
    return dict(evidence_scope=obj["evidence_scope"],endpoint=obj["endpoint"],reference_type=obj["reference_type"],planned_specimens=len(outputs),estimated_specimens=len(errors),specimen_coverage=len(errors)/len(outputs),bias_mm=float(errors.mean()) if len(errors) else None,mae_mm=float(np.abs(errors).mean()) if len(errors) else None,rmse_mm=float(np.sqrt(np.mean(errors**2))) if len(errors) else None,specimens=outputs,independent_reference_authenticated=False,physical_accuracy_verified=False,biological_generalization=False)
def fixture():
    import copy,hashlib
    digest=lambda x:hashlib.sha256(x.encode()).hexdigest()
    f=640.;b=.12
    P=np.array([[[f,0,512,0],[0,f,384,0],[0,0,1,0]],[[f,0,512,-f*b],[0,f,384,0],[0,0,1,0]]])
    x=np.array([[-.1,0,1.2],[.1,0,1.2]]);h=np.column_stack((x,np.ones(2)))
    uv=np.stack([(h@p.T)[:,:2]/(h@p.T)[:,2:] for p in P],axis=1).tolist()
    def specimen(name,n,reference):
        frames=[]
        for i in range(n):
            frames.append(dict(frame_id=str(i),left_sha256=digest(name+"L"+str(i)),right_sha256=digest(name+"R"+str(i)),skew_ms=.5,reviews=[dict(reviewer_id=r,blinded_to_reference_and_prediction=True,observed=True,uv=copy.deepcopy(uv)) for r in ("synthetic-A","synthetic-B")]))
        return dict(specimen_id=name,reference=dict(endpoint="straight_snout_to_caudal_tip_chord",type="independent_manual_chord",units="mm",value=reference,source_sha256=digest(name+"reference")),frames=frames)
    return dict(schema_version=1,evidence_scope="synthetic_fixture",endpoint="straight_snout_to_caudal_tip_chord",reference_type="independent_manual_chord",frozen_before_reference_review=True,calibration=dict(P=P.tolist(),coordinate_system="rectified_pixel_centers",projection_units="m",calibration_sha256=digest("synthetic"),width=1024,height=768),specimens=[specimen("synthetic-fish-A",3,198),specimen("synthetic-fish-B",7,204),specimen("synthetic-fish-C",2,200)])
def selftest(out=None):
    import copy
    f=fixture();r=evaluate(f)
    require(r["planned_specimens"]==3 and r["estimated_specimens"]==2,"incorrect independent denominator")
    require(abs(r["bias_mm"]+1)<1e-9 and abs(r["mae_mm"]-3)<1e-9 and abs(r["rmse_mm"]-math.sqrt(10))<1e-9,"incorrect equal specimen weighting")
    for field,value in (("skew_ms",21),("left_sha256","invalid")):
        bad=copy.deepcopy(f);bad["specimens"][0]["frames"][0][field]=value
        require(evaluate(bad)["estimated_specimens"]==1,"failed to abstain")
    bad=copy.deepcopy(f);bad["specimens"][0]["frames"][0]["reviews"][1]["uv"][0][0][0]+=3
    require(evaluate(bad)["estimated_specimens"]==1,"failed reviewer agreement gate")
    for change in ("duplicate_specimen","wrong_endpoint","wrong_units","duplicate_image","wrong_reference_type"):
        bad=copy.deepcopy(f)
        if change=="duplicate_specimen":bad["specimens"][1]["specimen_id"]=bad["specimens"][0]["specimen_id"]
        elif change=="wrong_endpoint":bad["specimens"][0]["reference"]["endpoint"]="anatomical_total_length"
        elif change=="wrong_units":bad["specimens"][0]["reference"]["units"]="cm"
        elif change=="duplicate_image":
            a,b=bad["specimens"][0]["frames"][:2];b["left_sha256"]=a["left_sha256"];b["right_sha256"]=a["right_sha256"]
        else:bad["specimens"][0]["reference"]["type"]="expert_stereo_chord"
        try:evaluate(bad)
        except ValueError:pass
        else:raise AssertionError(change+" accepted")
    if out:
        out.mkdir(parents=True,exist_ok=True)
        for name,obj in (("synthetic-input.json",f),("synthetic-result.json",r)):
            (out/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")
    print("AQT_LANDMARK_AUDIT_SELFTEST_PASS: known truth, equal specimen weighting, three abstention and five rejection cases")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--input",type=pathlib.Path);p.add_argument("--out",type=pathlib.Path);a=p.parse_args()
    if a.self_test:selftest(a.out)
    else:
        if not a.input or not a.out:raise ValueError("input and output required")
        a.out.write_text(json.dumps(evaluate(json.loads(a.input.read_text())),indent=2,allow_nan=False)+"\n")
