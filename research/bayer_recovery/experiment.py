"""Paired baseline versus encoding-aware decoding, exploratory only."""
import argparse, csv, hashlib, json, pathlib, sys, tempfile, time
from collections import Counter
import cv2,numpy as np
from decode import decode
from prefix_frames import fetch,pairs
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"segmentation_diagnostics"))
from diagnose import inspect_result, full_maps, CAL, CHECKPOINT
from pilot import weights,calibration
SETTINGS=("baseline_direct_640","bayer_direct_640","bayer_full_640","bayer_full_1024")
def main(out):
    import torch
    from ultralytics import YOLO
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    torch.set_num_threads(2);cv2.setNumThreads(1)
    data,meta=fetch();selected,counts=pairs(data)
    meta.update(counts)
    (out/"prefix.json").write_text(json.dumps(meta,indent=2)+"\n")
    del data
    dm,_,hashes=calibration()
    if hashes!=CAL:raise ValueError("calibration hash mismatch")
    fm=full_maps()
    rows=[]
    with tempfile.TemporaryDirectory(prefix="aqt-bayer-") as tmp:
        w=pathlib.Path(tmp)/"last.pt"
        if weights(w)!=CHECKPOINT:raise ValueError("checkpoint hash mismatch")
        model=YOLO(str(w),task="segment")
        for i,j,skew,left,right in selected:
            for k,(side,msg) in enumerate((("left",left),("right",right))):
                expected="gbrg" if side=="left" else "rggb"
                if msg["format"]!=f"bayer_{expected}8; png compressed bayer_{expected}8":raise ValueError("unexpected camera format")
                raw,old,new=decode(msg["payload"],msg["format"])
                if raw.shape!=(1536,2048):raise ValueError("unexpected image shape")
                old_rect=cv2.remap(old,*dm[k],cv2.INTER_LINEAR)
                new_rect=cv2.remap(new,*dm[k],cv2.INTER_LINEAR)
                full=cv2.resize(cv2.remap(new,*fm[k],cv2.INTER_LINEAR),(1024,768),interpolation=cv2.INTER_AREA)
                for name,img,size in zip(SETTINGS,(old_rect,new_rect,full,full),(640,640,640,1024)):
                    start=time.monotonic()
                    result=model.predict(img,device="cpu",imgsz=size,conf=.5,iou=.45,retina_masks=True,verbose=False,save=False,agnostic_nms=False,augment=False,max_det=300,half=False)
                    if len(result)!=1:raise ValueError("unexpected result count")
                    row=inspect_result(result[0],img.shape)
                    row.update(setting=name,left_ordinal=i,right_ordinal=j,camera=side,skew_ms=skew,format=msg["format"],
                        payload_sha256=hashlib.sha256(msg["payload"]).hexdigest(),input_sha256=hashlib.sha256(img.tobytes()).hexdigest(),
                        input_bgr_means=img.mean(axis=(0,1)).tolist(),elapsed_s=time.monotonic()-start)
                    rows.append(row)
                    (out/"partial.json").write_text(json.dumps(rows,allow_nan=False))
                    print("AQT_BAYER_INFERENCE",name,i,side,row["category"],row["mask_count"],flush=True)
    if len(rows)!=48 or len({(r["setting"],r["left_ordinal"],r["camera"]) for r in rows})!=48:raise ValueError("incomplete grid")
    summary=[]
    for name in SETTINGS:
        rr=[r for r in rows if r["setting"]==name];cat=Counter(r["category"] for r in rr)
        summary.append(dict(setting=name,images=len(rr),no_mask=cat["no_mask"],multiple_masks=cat["multiple_masks"],
            single_ineligible=cat["single_ineligible"],single_eligible=cat["single_eligible"],
            bilateral_eligible_pairs=sum(all(r["category"]=="single_eligible" for r in rr if r["left_ordinal"]==i) for i in range(6))))
    (out/"results.json").write_text(json.dumps(dict(exploratory=True,independent_fish_n=1,physical_accuracy_verified=False,
        whole_recording_verified=False,original_pilot_frame_set_reused=False,source_prefix=meta,weight_sha256=CHECKPOINT,calibration_sha256=CAL,
        summary=summary,rows=rows),indent=2,allow_nan=False)+"\n")
    with (out/"summary.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]));writer.writeheader();writer.writerows(summary)
    fig,ax=plt.subplots(4,12,figsize=(17,6),squeeze=False)
    for k,name in enumerate(SETTINGS):
        for j,(i,side) in enumerate((i,s) for i in range(6) for s in ("left","right")):
            r=next(r for r in rows if (r["setting"],r["left_ordinal"],r["camera"])==(name,i,side))
            a=ax[k,j];a.set(xlim=(0,1),ylim=(1,0),xticks=[],yticks=[])
            for d in r["detections"]:
                x,y,u,v=d["bbox_normalized"];a.add_patch(Rectangle((x,y),u-x,v-y,fill=False,lw=.8))
            a.text(.03,.97,str(r["mask_count"])+" masks",va="top",transform=a.transAxes,fontsize=7)
            if k==0:a.set_title(f"{i} {side[0].upper()}",fontsize=8)
            if j==0:a.set_ylabel(name,rotation=0,ha="right",fontsize=8)
    fig.suptitle("Paired Bayer decoding diagnostics: schematic boxes, not source pixels")
    fig.tight_layout();fig.savefig(out/"diagnostics.png",dpi=140);plt.close(fig)
    (out/"partial.json").unlink()
    print("AQT_BAYER_COMPLETE",json.dumps(summary),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False);main(a.out)
