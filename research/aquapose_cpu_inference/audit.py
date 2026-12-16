"""Limited standalone CPU OBB inference with published AquaPose weights.

Source: Lancaster, AquaPose YH Tutorial Dataset, DOI 10.5281/zenodo.22264079.
The public deposit is mixed-license; weights are AGPL-derived, not CC-BY.
This separate external-tool invocation is not packaged into aquaTrajectories,
not the full AquaPose detector wrapper, and not an accuracy/identity benchmark.
No images, predictions with spatial coordinates, or weights are published.
"""
import argparse,hashlib,json,math,os,pathlib,statistics,tempfile,time,zipfile
import cv2,numpy as np,torch,ultralytics
from ultralytics import YOLO
ROOT="aquapose-tutorial-data/"
ARCHIVE_SHA="d5f16c0ae54dae7a41db2dfeb0c749587af259b4b35d3abc29f986e11aa3bdac"
FILES={
"models/yolo_obb.pt":"4b3c22673f60b193aae42169d0304efbd98f69726331eb0bde852e4132b26586",
"videos/e3v829d-20260218T145915-150429.mp4":"ca74997fd772cc707612234f76ff80c46755b16df657e0391fe9ab55d76784f8",
"videos/e3v82e0-20260218T145915-150429.mp4":"cf9bbc374524504ca3da2872beed6dff6f9152d0639ae8852eb0f0e45fc20377",
"videos/e3v82f9-20260218T145915-150429.mp4":"1835e3c29add00b36ebbe9569460a88eacb4f8ed8226adb666a82c6dbbf66671"}
# Fixed, non-adaptive temporal samples. Decode sequentially, not by keyframe seeking.
FRAMES={0,300,600,899}
def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def run(archive,out):
    if not 0<archive.stat().st_size<=300*1024**2 or sha(archive)!=ARCHIVE_SHA:
        raise ValueError("published reference archive SHA-256/size mismatch")
    torch.set_num_threads(2)
    cv2.setNumThreads(1)
    torch.manual_seed(2026)
    with tempfile.TemporaryDirectory(prefix="aqt-aquapose-cpu-") as tmp:
        tmp=pathlib.Path(tmp)
        local={}
        with zipfile.ZipFile(archive) as z:
            for name,digest in FILES.items():
                member=z.getinfo(ROOT+name)
                if member.file_size>150*1024**2:raise ValueError("member size limit")
                target=tmp/pathlib.Path(name).name
                with z.open(member) as src,target.open("wb") as dst:
                    for chunk in iter(lambda:src.read(1024*1024),b""):dst.write(chunk)
                if sha(target)!=digest:raise ValueError("member SHA-256 mismatch")
                local[name]=target
        # The publicly published checkpoint is loaded in a disposable runner
        # with no private inputs or repository write token.
        model=YOLO(str(local["models/yolo_obb.pt"]),task="obb")
        predictions=[]
        for name,path in local.items():
            if not name.startswith("videos/"):continue
            cap=cv2.VideoCapture(str(path))
            if not cap.isOpened():raise ValueError("video decode unavailable")
            fps=float(cap.get(cv2.CAP_PROP_FPS))
            if not math.isfinite(fps) or abs(fps-30)>0.1:raise ValueError("unexpected nominal FPS")
            seen=set()
            try:
                for index in range(max(FRAMES)+1):
                    ok,frame=cap.read()
                    if not ok:raise ValueError("short video at frame "+str(index))
                    if index not in FRAMES:continue
                    seen.add(index)
                    if frame.shape!=(1200,1600,3) or frame.dtype!=np.uint8:raise ValueError("unexpected original frame geometry")
                    start=time.perf_counter()
                    res=model.predict(frame,device="cpu",imgsz=640,conf=.5,iou=.45,verbose=False,save=False)
                    elapsed=time.perf_counter()-start
                    if len(res)!=1 or res[0].obb is None:raise ValueError("expected oriented-box prediction")
                    obb=res[0].obb
                    c=obb.conf.detach().cpu().numpy().astype(float)
                    boxes=obb.xywhr.detach().cpu().numpy().astype(float)
                    classes=obb.cls.detach().cpu().numpy().astype(float)
                    if boxes.shape!=(len(c),5) or classes.shape!=(len(c),) or not np.isfinite(boxes).all() or not np.isfinite(c).all() or not np.isfinite(classes).all() or np.any((c<0)|(c>1)) or np.any(boxes[:,2:4]<=0):
                        raise ValueError("invalid model output geometry or confidence")
                    predictions.append(dict(camera=path.name.split("-")[0],source_frame_index=index,
                        source_nominal_fps=fps,decoded_bgr_sha256=hashlib.sha256(frame.tobytes()).hexdigest(),
                        input_width=1600,input_height=1200,detections=len(c),
                        median_detection_confidence=float(np.median(c)) if len(c) else None,
                        elapsed_seconds=elapsed))
            finally:cap.release()
            if seen!=FRAMES:raise ValueError("frame selection mismatch")
        if len(predictions)!=12 or sum(r["detections"] for r in predictions)==0:
            raise ValueError("no meaningful real-frame detector output")
        result={"dataset_doi":"10.5281/zenodo.22264079","archive_sha256":ARCHIVE_SHA,
            "source_member_sha256":FILES,"device":"cpu","torch":torch.__version__,"ultralytics":ultralytics.__version__,
            "opencv":cv2.__version__,"standalone_prediction_settings":{"imgsz":640,"conf":.5,"iou":.45},
            "sampled_frames":len(predictions),"total_detections":sum(r["detections"] for r in predictions),
            "median_seconds_per_sample":statistics.median(r["elapsed_seconds"] for r in predictions),
            "sample_results":predictions,"new_inference_executed":True,
            "upstream_full_pipeline_parity":False,"detection_accuracy_verified":False,
            "identity_verified":False,"physical_validation":False,"raw_data_retained":False,
            "license_note":"External standalone invocation of AGPL-derived weights; no weights or source video redistributed."}
        out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        print("AQT_AQUAPOSE_ACTUAL_CPU_INFERENCE_PASS",result["sampled_frames"],"frames",result["total_detections"],"detections")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("archive",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    run(a.archive,a.out)
