"""Fixed-frame, external segmentation + native R stereo pilot.

No tuning to the known 31.5 cm value. Report all six planned frame outcomes.
The robust 3D longitudinal extent is an operational proxy, not an anatomically
reviewed snout-tail total length. One fish is one independent biological unit.
"""
import argparse,csv,hashlib,json,math,pathlib,subprocess,sys,tempfile,urllib.request
import numpy as np
import cv2,yaml
from geometry import correspondences,extent
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"remote_zip"))
from selective_bag_intake import run
sys.path.insert(0,str(ROOT/"fishsizing_metadata"))
from audit import retrieve
REF="69a365f4513c4e3fd3d634bd98c73b933ddd94c1"
WEIGHT_SHA="12da7257c332c22b928a7af103d2d16ec3b17cf1"
WEIGHT_SIZE=45233455
SAMPLES=(0,5,10,15,20,25)
def weights(path):
    u=f"https://raw.githubusercontent.com/Caterina1996/fish_sizing/{REF}/model/last.pt"
    req=urllib.request.Request(u,headers={"User-Agent":"AquaTrajectories-research"})
    git=hashlib.sha1(f"blob {WEIGHT_SIZE}\0".encode());sha=hashlib.sha256();n=0
    with urllib.request.urlopen(req,timeout=60) as f,path.open("xb") as out:
        while True:
            chunk=f.read(1024**2)
            if not chunk:break
            n+=len(chunk)
            if n>WEIGHT_SIZE:raise ValueError("weight size cap")
            git.update(chunk);sha.update(chunk);out.write(chunk)
    if n!=WEIGHT_SIZE or git.hexdigest()!=WEIGHT_SHA:raise ValueError("weight blob mismatch")
    return sha.hexdigest()

def calibration():
    maps=[];ps=[];hashes={}
    for side in ("left","right"):
        raw,digest=retrieve(f"calibrations/dataset_1/2024_11_12/{side}.yaml")
        hashes[side]=digest;y=yaml.safe_load(raw)
        if (y["image_width"],y["image_height"])!=(2048,1536):raise ValueError("unexpected calibration dimensions")
        K=np.array(y["camera_matrix"]["data"],float).reshape(3,3)
        D=np.array(y["distortion_coefficients"]["data"],float)
        R=np.array(y["rectification_matrix"]["data"],float).reshape(3,3)
        P=np.array(y["projection_matrix"]["data"],float).reshape(3,4)
        # Directly rectify to half-resolution using scaled projection matrices.
        P[:2]*=.5
        maps.append(cv2.initUndistortRectifyMap(K,D,R,P[:,:3],(1024,768),cv2.CV_32FC1))
        ps.append(P)
    return maps,ps,hashes

def read_pairs(path):
    from rosbags.highlevel import AnyReader
    with AnyReader([path]) as reader:
        con=[c for c in reader.connections if c.msgtype=="sensor_msgs/msg/CompressedImage"]
        left=[c for c in con if "left" in c.topic.lower()];right=[c for c in con if "right" in c.topic.lower()]
        if len(left)!=1 or len(right)!=1:raise ValueError("pilot requires unique compressed stereo streams")
        samples={left[0].id:[],right[0].id:[]}
        for c,t,raw in reader.messages(connections=left+right):
            lst=samples[c.id]
            if len(lst)<30:
                m=reader.deserialize(raw,c.msgtype);h=m.header.stamp
                ts=int(h.sec)*10**9+int(h.nanosec)
                lst.append((ts,bytes(m.data)))
            if all(len(x)==30 for x in samples.values()):break
        l,r=samples[left[0].id],samples[right[0].id]
        if len(l)!=30 or len(r)!=30 or any(x[0]<=0 for x in l+r) or any(b[0]<=a[0] for xs in (l,r) for a,b in zip(xs,xs[1:])):
            raise ValueError("insufficient or invalid source header timestamps")
        candidates=sorted((abs(a[0]-b[0]),i,j) for i,a in enumerate(l) for j,b in enumerate(r))
        pairs={};used=set()
        for dt,i,j in candidates:
            if dt>20_000_000:break
            if i not in pairs and j not in used:pairs[i]=(j,dt);used.add(j)
        for i in SAMPLES:
            if i not in pairs:yield i,None,None,None;continue
            j,dt=pairs[i]
            imgs=[cv2.imdecode(np.frombuffer(x[1],dtype=np.uint8),cv2.IMREAD_COLOR) for x in (l[i],r[j])]
            if any(x is None or x.shape!=(1536,2048,3) for x in imgs):raise ValueError("invalid original stereo frame")
            yield i,imgs[0],imgs[1],dt/1e6

def mask(model,image):
    results=model.predict(image,device="cpu",imgsz=640,conf=.5,iou=.45,retina_masks=True,verbose=False,save=False)
    if len(results)!=1 or results[0].masks is None or len(results[0].masks.data)!=1:
        raise ValueError("not exactly one segmented fish")
    m=results[0].masks.data[0].cpu().numpy()>0.5
    if m.shape!=image.shape[:2]:raise ValueError("unexpected segmentation geometry")
    yy,xx=np.where(m)
    if len(xx)<500 or min(xx.min(),yy.min(),m.shape[1]-1-xx.max(),m.shape[0]-1-yy.max())<5:
        raise ValueError("mask too small or near image border")
    return m

def analyze(path,intake,out,work,model,weight_hash):
    if intake["member_integrity"]["sha256"]!="5b4fcb3e099ebe7fa946f3a94bef87855b29aeef2d75626a62fcc30748c6b374":
        raise ValueError("recording differs from verified intake")
    maps,P,calhash=calibration()
    if calhash!={"left":"455cad0870f9f14250aff032bc3894899cee224c09700670206f38c247def138","right":"d9cace325f54c078b6b88cc43afadf85a50661be3cd6b8e906d0d9c3eda79ae3"}:
        raise ValueError("calibration differs from qualified preflight")
    if not hasattr(cv2,"ximgproc"):raise RuntimeError("required OpenCV contrib stereo backend absent")
    matcher=cv2.StereoSGBM_create(minDisparity=20,numDisparities=96,blockSize=7,
        P1=8*7**2,P2=24*7**2,disp12MaxDiff=1,uniquenessRatio=25,
        speckleWindowSize=100,speckleRange=2,mode=cv2.STEREO_SGBM_MODE_HH)
    reverse=cv2.ximgproc.createRightMatcher(matcher)
    rows=[];export=[]
    for i,left,right,skew in read_pairs(path):
        r={"planned_left_ordinal":i,"pair_skew_ms":skew,"status":"rejected"}
        try:
            if left is None:raise ValueError("no one-to-one stereo pair within 20 ms")
            images=[cv2.remap(im,*mp,cv2.INTER_LINEAR) for im,mp in zip((left,right),maps)]
            masks=[mask(model,im) for im in images]
            gray=[cv2.cvtColor(im,cv2.COLOR_BGR2GRAY) for im in images]
            dl=matcher.compute(*gray).astype(float)/16
            dr=reverse.compute(*gray[::-1]).astype(float)/16
            pts,xy=correspondences(dl,dr,*masks,*P)
            frac=len(pts)/int(masks[0].sum())
            r.update(stereo_supported_points=len(pts),left_mask_support_fraction=frac)
            if frac<.30:raise ValueError("less than 30% stereo mask support")
            if len(pts)<500:raise ValueError("fewer than 500 stereo points")
            # Deterministic bounded spatial raster-order subsample for R DLT.
            ix=np.linspace(0,len(pts)-1,min(len(pts),4000),dtype=int)
            m=extent(pts[ix]);r.update(m,status="accepted")
            export.extend((i,*a,*b) for a,b in zip(xy[ix],pts[ix]))
        except ValueError as e:r["reason"]=str(e)
        rows.append(r)
    accepted=[r["extent_cm"] for r in rows if r["status"]=="accepted"]
    # Ground truth is revealed only for the descriptive discrepancy calculation.
    manual=intake["reference"]["manual_total_length_cm"]
    result={"physical_id":"Fish 0","biological_context":"Dataset A post-mortem simulated swimming","manual_total_length_cm":manual,"planned_frames":len(SAMPLES),
        "frame_results":rows,"accepted_frames":len(accepted),"independent_fish_n":1,
        "endpoint":"1st-to-99th percentile span along leading 3D PCA axis; not reviewed anatomical total length",
        "median_extent_cm":float(np.median(accepted)) if accepted else None,
        "median_extent_minus_manual_total_length_cm":float(np.median(accepted)-manual) if accepted else None,
        "weight_git_blob":WEIGHT_SHA,"weight_sha256":weight_hash,"calibration_sha256":calhash,
        "source_member_sha256":intake["member_integrity"]["sha256"],"physical_accuracy_verified":False,
        "clock_independently_verified":False,"biological_generalization":False}
    (out/"pilot.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (work/"matches.csv").open("w",newline="") as s:
        w=csv.writer(s);w.writerow(["frame","u1","v1","u2","v2","x","y","z"]);w.writerows(export)
    (work/"projections.json").write_text(json.dumps([p.tolist() for p in P]))
    if export:
        subprocess.run(["Rscript",str(ROOT/"fishsizing_pilot"/"verify_native.R"),str(work),str(out)],check=True)
    else:
        (out/"native-parity-not-executed.txt").write_text("No accepted frames: native geometry comparison unavailable.\n")
    print("AQT_FISHSIZING_PILOT_COMPLETE",len(accepted),"of",len(SAMPLES),"accepted frames")

def main(out):
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(2);cv2.setNumThreads(1)
    with tempfile.TemporaryDirectory(prefix="aqt-pilot-") as d:
        work=pathlib.Path(d);w=work/"last.pt";h=weights(w)
        if h!="7d1e41de1b55c0c3b7cccd4a17547fa547b34ad53a3a7a0132f58b2b008c55ad":raise ValueError("checkpoint differs from qualified preflight")
        model=YOLO(str(w),task="segment")
        run(out/"intake.json",after_intake=lambda p,r:analyze(p,r,out,work,model,h))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False);main(a.out)
