"""Exploratory stereo extent after frozen segmentation configuration D.
Uses identical source prefix; no independent biological validation or tuning.
"""
import argparse,csv,hashlib,json,pathlib,subprocess,sys,tempfile
import cv2,numpy as np
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"bayer_recovery"))
from decode import decode
from prefix_frames import fetch,pairs
sys.path.insert(0,str(ROOT/"segmentation_diagnostics"))
from diagnose import full_maps,inspect_result,CAL,CHECKPOINT
from pilot import weights,calibration
from geometry import correspondences,extent
def adjusted_projections(P):
    # pilot.calibration returns projection rows scaled by 0.5.
    # Area resize by 2 maps original centers x to x/2 - .25.
    # Apply the common principal-point offset to both cameras.
    A=np.array([[1.,0.,-.25],[0.,1.,-.25],[0.,0.,1.]])
    return [A@p for p in P]
def selftest():
    P1=np.array([[600.,0,512,0],[0,600,384,0],[0,0,1,0]])
    P2=P1.copy();P2[0,3]=-72
    P=[p.copy() for p in (P1,P2)]
    for p in P:p[:2]*=.5
    q=adjusted_projections(P)
    X=np.array([[.15,-.1,1.],[.2,.3,2.],[-.2,.4,1.4],[.0,.0,1.8]])
    for p,a in zip((P1,P2),q):
        h=np.column_stack((X,np.ones(len(X))))
        old=h@p.T;new=h@a.T
        assert np.allclose(new[:,:2]/new[:,2:],.5*(old[:,:2]/old[:,2:])-.25,atol=1e-12)
    assert np.isclose(-q[1][0,3]/q[0][0,0],.12)
    print("AQT_DOWNSAMPLE_PROJECTION_PASS")
def analyze(out,prior,work):
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(2);cv2.setNumThreads(1)
    data,meta=fetch();selected,counts=pairs(data);del data
    meta.update(counts)
    (out/"prefix.json").write_text(json.dumps(meta,indent=2)+"\n")
    _,P,hashes=calibration()
    if hashes!=CAL:raise ValueError("calibration hash mismatch")
    P=adjusted_projections(P);fm=full_maps()
    checkpoint=work/"last.pt"
    if weights(checkpoint)!=CHECKPOINT:raise ValueError("checkpoint hash mismatch")
    model=YOLO(str(checkpoint),task="segment")
    prior_rows={(r["left_ordinal"],r["camera"]):r for r in prior["rows"] if r["setting"]=="bayer_full_1024"}
    if len(prior_rows)!=12:raise ValueError("incomplete prior configuration")
    matcher=cv2.StereoSGBM_create(minDisparity=20,numDisparities=96,blockSize=7,P1=8*7**2,P2=24*7**2,disp12MaxDiff=1,uniquenessRatio=25,speckleWindowSize=100,speckleRange=2,mode=cv2.STEREO_SGBM_MODE_HH)
    reverse=cv2.ximgproc.createRightMatcher(matcher)
    rows=[];export=[]
    for i,j,skew,left,right in selected:
        r={"planned_left_ordinal":i,"right_ordinal":j,"pair_skew_ms":skew,"status":"rejected","segmentation":[]}
        images=[];masks=[]
        for k,(side,msg) in enumerate((("left",left),("right",right))):
            expected="gbrg" if side=="left" else "rggb"
            if msg["format"]!=f"bayer_{expected}8; png compressed bayer_{expected}8":raise ValueError("unexpected encoding")
            raw,_,color=decode(msg["payload"],msg["format"])
            if raw.shape!=(1536,2048):raise ValueError("unexpected shape")
            im=cv2.resize(cv2.remap(color,*fm[k],cv2.INTER_LINEAR),(1024,768),interpolation=cv2.INTER_AREA)
            prev=prior_rows[i,side]
            if (hashlib.sha256(msg["payload"]).hexdigest()!=prev["payload_sha256"] or hashlib.sha256(im.tobytes()).hexdigest()!=prev["input_sha256"] or j!=prev["right_ordinal"] or skew!=prev["skew_ms"]):raise ValueError("prior source or input mismatch")
            pred=model.predict(im,device="cpu",imgsz=1024,conf=.5,iou=.45,retina_masks=True,verbose=False,save=False,agnostic_nms=False,augment=False,max_det=300,half=False)
            if len(pred)!=1:raise ValueError("unexpected prediction count")
            info=inspect_result(pred[0],im.shape)
            info.update(camera=side,prior_category=prev["category"],category_reproduced=info["category"]==prev["category"])
            r["segmentation"].append(info);images.append(im)
            masks.append(pred[0].masks.data[0].cpu().numpy()>.5 if info["category"]=="single_eligible" else None)
        try:
            if any(m is None for m in masks):raise ValueError("bilateral segmentation gate failed")
            gray=[cv2.cvtColor(im,cv2.COLOR_BGR2GRAY) for im in images]
            dl=matcher.compute(*gray).astype(float)/16
            dr=reverse.compute(*gray[::-1]).astype(float)/16
            pts,xy=correspondences(dl,dr,*masks,*P)
            frac=len(pts)/int(masks[0].sum())
            r.update(stereo_supported_points=len(pts),left_mask_support_fraction=frac)
            if frac<.30:raise ValueError("less than 30% stereo mask support")
            if len(pts)<500:raise ValueError("fewer than 500 stereo points")
            ix=np.linspace(0,len(pts)-1,min(len(pts),4000),dtype=int)
            m=extent(pts[ix]);r.update(m,status="accepted")
            export.extend((i,*a,*b) for a,b in zip(xy[ix],pts[ix]))
        except ValueError as e:r["reason"]=str(e)
        rows.append(r)
        (out/"partial.json").write_text(json.dumps(rows,allow_nan=False))
        print("AQT_PREFIX_STEREO_FRAME",i,r["status"],r.get("reason","accepted"),flush=True)
    values=[r["extent_cm"] for r in rows if r["status"]=="accepted"]
    result={"exploratory":True,"independent_fish_n":1,"physical_id":"Fish 0","biological_context":"Dataset A post-mortem simulated swimming",
       "manual_total_length_cm":31.5,"planned_frames":6,"frame_results":rows,"accepted_frames":len(values),
       "endpoint":"1st-to-99th percentile span along leading 3D PCA axis; not reviewed anatomical total length",
       "median_extent_cm":float(np.median(values)) if values else None,
       "median_extent_minus_manual_total_length_cm":float(np.median(values)-31.5) if values else None,
       "configuration":"bayer_full_1024","prior_artifact_id":17063261314,"source_prefix":meta,"weight_sha256":CHECKPOINT,"calibration_sha256":CAL,
       "physical_accuracy_verified":False,"clock_independently_verified":False,"biological_generalization":False}
    (out/"pilot.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (work/"matches.csv").open("w",newline="") as s:
        w=csv.writer(s);w.writerow(["frame","u1","v1","u2","v2","x","y","z"]);w.writerows(export)
    (work/"projections.json").write_text(json.dumps([p.tolist() for p in P]))
    if export:
        subprocess.run(["Rscript",str(ROOT/"fishsizing_pilot"/"verify_native.R"),str(work),str(out)],check=True)
    else:(out/"native-parity-not-executed.txt").write_text("No accepted frames: native geometry comparison unavailable.\n")
    (out/"partial.json").unlink()
    print("AQT_PREFIX_STEREO_COMPLETE",len(values),"of",len(rows),"accepted frames",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",nargs="?",type=pathlib.Path);p.add_argument("prior",nargs="?",type=pathlib.Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:selftest()
    else:
        a.out.mkdir(parents=True,exist_ok=False)
        prior=json.loads((a.prior/"results.json").read_text())
        with tempfile.TemporaryDirectory(prefix="aqt-prefix-stereo-") as tmp:analyze(a.out,prior,pathlib.Path(tmp))
