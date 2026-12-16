"""Qualify actual pinned model and calibration before any heavy video acquisition.

This smoke test uses a synthetic blank raster, not an underwater observation.
It does not evaluate detection accuracy, recall, metric accuracy or length.
"""
import argparse,json,math,pathlib,tempfile
import cv2,numpy as np,torch,ultralytics
from ultralytics import YOLO
from pilot import weights,calibration,WEIGHT_SHA
from geometry import correspondences

def run(out):
    torch.set_num_threads(2);cv2.setNumThreads(1)
    if not hasattr(cv2,"ximgproc"):raise RuntimeError("required OpenCV contrib stereo backend absent")
    maps,P,hashes=calibration()
    for x,y in maps:
        if x.shape!=(768,1024) or y.shape!=x.shape or not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError("invalid rectification maps")
    f=float(P[0][0,0]);baseline=-float(P[1][0,3])/f
    if not .1<baseline<.2:raise ValueError("unexpected source-calibration baseline")
    # Known-answer disparity at the actual calibrated focal length and
    # baseline. This tests the coordinate convention, not a measured scene.
    d=f*baseline
    dl=np.full((768,1024),d);dr=np.full_like(dl,-d)
    ml=np.zeros(dl.shape,bool);ml[300:310,500:560]=True
    mr=np.zeros_like(ml);mr[300:310,400:480]=True
    points,matches=correspondences(dl,dr,ml,mr,*P)
    if len(points)!=600 or np.max(np.abs(points[:,2]-1))>1e-12:
        raise ValueError("actual calibration known-answer support mismatch")
    # Exercise exactly the matcher API required by the pilot.
    matcher=cv2.StereoSGBM_create(minDisparity=20,numDisparities=96,blockSize=7,
        P1=8*7**2,P2=24*7**2,disp12MaxDiff=1,uniquenessRatio=25,
        speckleWindowSize=100,speckleRange=2,mode=cv2.STEREO_SGBM_MODE_HH)
    reverse=cv2.ximgproc.createRightMatcher(matcher)
    rng=np.random.default_rng(2026)
    a=rng.integers(0,256,(128,256),dtype=np.uint8)
    q=matcher.compute(a,a);r=reverse.compute(a,a)
    if q.shape!=a.shape or r.shape!=a.shape:raise RuntimeError("matcher result shape")
    with tempfile.TemporaryDirectory(prefix="aqt-model-preflight-") as tmp:
        path=pathlib.Path(tmp)/"last.pt";sha=weights(path)
        model=YOLO(str(path),task="segment")
        if model.task!="segment":raise ValueError("checkpoint not a segmentation model")
        img=np.zeros((768,1024,3),dtype=np.uint8)
        predictions=model.predict(img,device="cpu",imgsz=640,conf=.5,iou=.45,retina_masks=True,verbose=False,save=False)
        if len(predictions)!=1:raise RuntimeError("unexpected prediction result count")
        p=predictions[0]
        if p.orig_shape!=(768,1024):raise RuntimeError("prediction image geometry mismatch")
        if p.masks is not None and tuple(p.masks.data.shape[1:])!=(768,1024):
            raise RuntimeError("mask shape mismatch")
        result={"model_git_blob":WEIGHT_SHA,"model_sha256":sha,"task":model.task,
            "torch":torch.__version__,"ultralytics":ultralytics.__version__,
            "opencv":cv2.__version__,"calibration_sha256":hashes,
            "rectified_focal_half_resolution_px":f,"baseline_source_units_m":baseline,
            "actual_calibration_known_answer_points":len(points),
            "max_known_answer_depth_difference_m":float(np.max(np.abs(points[:,2]-1))),
            "matcher_api_executed":True,"synthetic_raster_model_inference":True,
            "synthetic_raster_detections":len(p.boxes) if p.boxes is not None else 0,
            "raw_recording_downloaded":False,"physical_accuracy_verified":False,
            "actual_fish_inference_executed":False}
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_FISHSIZING_MODEL_CALIBRATION_PREFLIGHT_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    run(a.out)
