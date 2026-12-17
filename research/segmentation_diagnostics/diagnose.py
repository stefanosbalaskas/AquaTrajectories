"""Exploratory paired segmentation diagnosis, not a length experiment.
No new independent fish; no selection on the physical reference.
Only numerical diagnostics and schematic bounding boxes leave temporary storage.
"""
import argparse, csv, hashlib, json, pathlib, sys, tempfile, time
from collections import Counter
import numpy as np
import cv2, yaml
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"fishsizing_pilot"))
from pilot import weights, calibration, read_pairs, SAMPLES, WEIGHT_SHA
from selective_bag_intake import run
from audit import retrieve
BAG="5b4fcb3e099ebe7fa946f3a94bef87855b29aeef2d75626a62fcc30748c6b374"
CHECKPOINT="7d1e41de1b55c0c3b7cccd4a17547fa547b34ad53a3a7a0132f58b2b008c55ad"
CAL={"left":"455cad0870f9f14250aff032bc3894899cee224c09700670206f38c247def138","right":"d9cace325f54c078b6b88cc43afadf85a50661be3cd6b8e906d0d9c3eda79ae3"}
# Fixed diagnostic ladder. Only one setting changes between B/C, C/D,
# D/E; F probes raw vs rectified and G probes lower confidence.
SETTINGS=[
 ("A_baseline","direct",640,.5,False,False),
 ("B_full_rect","full",640,.5,False,False),
 ("C_size","full",1024,.5,False,False),
 ("D_agnostic","full",1024,.5,True,False),
 ("E_augment","full",1024,.5,True,True),
 ("F_raw","raw",1024,.5,True,True),
 ("G_low_conf","full",1024,.1,True,True),
]
def full_maps():
    maps=[]
    for side in ("left","right"):
        raw,h=retrieve(f"calibrations/dataset_1/2024_11_12/{side}.yaml")
        if h!=CAL[side]:raise ValueError("calibration hash changed")
        y=yaml.safe_load(raw)
        K=np.array(y["camera_matrix"]["data"],float).reshape(3,3)
        D=np.array(y["distortion_coefficients"]["data"],float)
        R=np.array(y["rectification_matrix"]["data"],float).reshape(3,3)
        P=np.array(y["projection_matrix"]["data"],float).reshape(3,4)
        maps.append(cv2.initUndistortRectifyMap(K,D,R,P,(2048,1536),cv2.CV_16SC2))
    return maps
def inspect_result(result,shape):
    h,w=shape[:2]
    boxes=result.boxes
    masks=result.masks
    nb=0 if boxes is None else len(boxes)
    nm=0 if masks is None else len(masks.data)
    if nm and nb!=nm:raise ValueError("box-mask mismatch")
    detections=[]
    for k in range(nb):
        box=boxes.xyxy[k].cpu().numpy().astype(float)
        d={"confidence":float(boxes.conf[k]),"class_id":int(boxes.cls[k]),
           "bbox_normalized":[float(x) for x in box/np.array([w,h,w,h])],
           "mask_pixels":None,"border_distance_px":None,"baseline_mask_eligible":False}
        if nm:
            m=masks.data[k].cpu().numpy()>.5
            if m.shape!=(h,w):raise ValueError("unexpected retina mask geometry")
            yy,xx=np.where(m);d["mask_pixels"]=int(len(xx))
            if len(xx):
                b=int(min(xx.min(),yy.min(),w-1-xx.max(),h-1-yy.max()))
                d["border_distance_px"]=b
                d["baseline_mask_eligible"]=bool(len(xx)>=500 and b>=5)
        detections.append(d)
    category="no_mask" if nm==0 else "multiple_masks" if nm!=1 else "single_eligible" if detections[0]["baseline_mask_eligible"] else "single_ineligible"
    return {"box_count":nb,"mask_count":nm,"category":category,"detections":detections}
def summarize(rows):
    expected={(s[0],i,c) for s in SETTINGS for i in SAMPLES for c in ("left","right")}
    keys=[(r["setting"],r["ordinal"],r["camera"]) for r in rows]
    if len(keys)!=len(expected) or set(keys)!=expected:raise ValueError("incomplete or duplicated inference grid")
    result=[]
    for setting,*_ in SETTINGS:
        r=[x for x in rows if x["setting"]==setting]
        cats=Counter(x["category"] for x in r)
        result.append({"setting":setting,"images":len(r),"no_mask":cats["no_mask"],
         "multiple_masks":cats["multiple_masks"],"single_ineligible":cats["single_ineligible"],
         "single_eligible":cats["single_eligible"],
         "left_eligible_frames":sum(x["camera"]=="left" and x["category"]=="single_eligible" for x in r),
         "both_eligible_pairs":sum(all(x["category"]=="single_eligible" for x in r if x["ordinal"]==i) for i in SAMPLES)})
    return result
def plot(rows,out):
    # Schematic: no source pixels, masks, or footage.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    fig,ax=plt.subplots(len(SETTINGS),12,figsize=(18,10),squeeze=False)
    for k,s in enumerate(SETTINGS):
        for j,(i,c) in enumerate((i,c) for i in SAMPLES for c in ("left","right")):
            r=next(x for x in rows if (x["setting"],x["ordinal"],x["camera"])==(s[0],i,c))
            a=ax[k,j];a.set_xlim(0,1);a.set_ylim(1,0);a.set_xticks([]);a.set_yticks([])
            for d in r["detections"]:
                x,y,u,v=d["bbox_normalized"]
                a.add_patch(Rectangle((x,y),u-x,v-y,fill=False,edgecolor="black",linewidth=.7))
            a.text(.03,.97,str(r["mask_count"])+" masks",transform=a.transAxes,va="top",fontsize=7)
            if k==0:a.set_title(f"{i} {c[0].upper()}",fontsize=8)
            if j==0:a.set_ylabel(s[0],rotation=0,ha="right",fontsize=8)
    fig.suptitle("Exploratory segmentation: schematic detector boxes (not source images)")
    fig.tight_layout();fig.savefig(out/"box_diagnostics.png",dpi=140);plt.close(fig)
def analyze(path,intake,out,model):
    if intake["member_integrity"]["sha256"]!=BAG:raise ValueError("recording hash mismatch")
    dm,_,hashes=calibration()
    if hashes!=CAL:raise ValueError("direct calibration mismatch")
    fm=full_maps()
    rows=[]
    for i,left,right,skew in read_pairs(path):
        if left is None:raise ValueError("planned stereo pair missing")
        for camera,j,im in [("left",0,left),("right",1,right)]:
            images={"direct":cv2.remap(im,*dm[j],cv2.INTER_LINEAR),
                    "full":cv2.resize(cv2.remap(im,*fm[j],cv2.INTER_LINEAR),(1024,768),interpolation=cv2.INTER_AREA),
                    "raw":cv2.resize(im,(1024,768),interpolation=cv2.INTER_AREA)}
            for name,kind,size,conf,agnostic,aug in SETTINGS:
                img=images[kind]
                kw=dict(device="cpu",imgsz=size,conf=conf,iou=.45,retina_masks=True,verbose=False,save=False,
                         agnostic_nms=agnostic,augment=aug,max_det=300,half=False)
                start=time.monotonic();res=model.predict(img,**kw)
                if len(res)!=1:raise ValueError("unexpected number of result objects")
                r=inspect_result(res[0],img.shape)
                r.update(setting=name,ordinal=i,camera=camera,pair_skew_ms=skew,elapsed_s=time.monotonic()-start,
                         input_sha256=hashlib.sha256(img.tobytes()).hexdigest())
                rows.append(r)
                print("AQT_SEG_DIAG",name,i,camera,r["category"],r["mask_count"],flush=True)
                # Retain partial diagnostics even on a later failure.
                (out/"partial.json").write_text(json.dumps(rows,allow_nan=False))
    summary=summarize(rows)
    result={"exploratory":True,"independent_fish_n":1,"physical_measurement_executed":False,
            "source_member_sha256":BAG,"weight_sha256":CHECKPOINT,"calibration_sha256":CAL,
            "settings":[dict(zip(("name","preprocessing","imgsz","confidence","agnostic_nms","augment"),s)) for s in SETTINGS],
            "note":"CPU predict only; no tracking or GPU replication; augmentation may be ignored by model; max_det=300 fixed across conditions; upstream uses 250.",
            "summary":summary,"rows":rows}
    (out/"diagnostics.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (out/"summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    plot(rows,out)
    (out/"partial.json").unlink()
    print("AQT_SEG_DIAG_COMPLETE",len(rows),"inferences",flush=True)
def main(out):
    import torch
    from ultralytics import YOLO
    torch.set_num_threads(2);cv2.setNumThreads(1)
    with tempfile.TemporaryDirectory(prefix="aqt-segdiag-") as tmp:
        w=pathlib.Path(tmp)/"last.pt"
        if weights(w)!=CHECKPOINT:raise ValueError("checkpoint hash mismatch")
        model=YOLO(str(w),task="segment")
        run(out/"intake.json",after_intake=lambda p,r:analyze(p,r,out,model))
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False);main(a.out)
