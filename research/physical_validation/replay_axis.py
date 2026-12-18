"""Replay the frozen D configuration and instrument rejected geometry.
No length estimate, new acceptance rule, or raw data is published.
"""
import argparse,json,pathlib,sys,tempfile,time
from urllib.error import HTTPError,URLError
import numpy as np
from axis_diagnostics import diagnostics,selftest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"bayer_recovery"))
import stereo_extent as frozen
import nested_prefix

def retry_metadata(read, record, pause=time.sleep):
    for i in range(3):
        try:return read(record)
        except HTTPError as e:
            if e.code not in (429,500,502,503,504) or i==2:raise
            e.close()
        except (TimeoutError,URLError):
            if i==2:raise
        pause(2**i)

def retry_selftest():
    calls=[];delays=[]
    def transient(record):
        calls.append(record)
        if len(calls)<3:raise TimeoutError('fixture')
        return {'id':record}
    assert retry_metadata(transient,123,delays.append)=={'id':123}
    assert calls==[123]*3 and delays==[1,2]
    calls.clear();delays.clear()
    def permanent(record):
        calls.append(record);raise ValueError('invalid metadata')
    try:retry_metadata(permanent,123,delays.append)
    except ValueError:pass
    else:raise AssertionError('invalid metadata accepted')
    assert calls==[123] and delays==[]
    print('AQT_METADATA_RETRY_SELFTEST_PASS')

def main(out,prior,old):
    old_rows=old["frame_results"]
    assert old["accepted_frames"]==0 and len(old_rows)==6 and old["configuration"]=="bayer_full_1024"
    targets=[r for r in old_rows if "stereo_supported_points" in r]
    assert len(targets)==5 and all(r["reason"]=="longitudinal axis exceeds 30 degree elevation" for r in targets)
    state={"points":None,"xy":None}
    records=[]
    original_correspondences=frozen.correspondences
    original_extent=frozen.extent
    original_metadata=nested_prefix.record_meta
    nested_prefix.record_meta=lambda record:retry_metadata(original_metadata,record)
    def capture(*args):
        p,q=original_correspondences(*args)
        state.update(points=p,xy=q)
        return p,q
    def audit(sample):
        previous=targets[len(records)]
        p,q=state["points"],state["xy"]
        ix=np.linspace(0,len(p)-1,min(len(p),4000),dtype=int)
        if len(p)!=previous["stereo_supported_points"] or not np.array_equal(sample,p[ix]):raise RuntimeError("frozen point count or sample mismatch")
        rec=diagnostics(p,q)
        rec["left_ordinal"]=previous["planned_left_ordinal"]
        # The historical gate is called unchanged. An unexpected acceptance
        # terminates this replay rather than publishing an unplanned estimate.
        try:original_extent(sample)
        except ValueError as e:
            if str(e)!=previous["reason"]:raise RuntimeError("frozen rejection changed") from e
            rec["historical_rejection"]=str(e);records.append(rec)
            (out/"axis-partial.json").write_text(json.dumps(records,indent=2,allow_nan=False)+"\n")
            raise
        raise RuntimeError("historical rejection unexpectedly became acceptance")
    frozen.correspondences=capture;frozen.extent=audit
    try:
        with tempfile.TemporaryDirectory(prefix="aqt-axis-") as tmp:frozen.analyze(out,prior,pathlib.Path(tmp))
    except Exception as e:
        (out/"failure.json").write_text(json.dumps({"error_type":type(e).__name__,"reason":str(e),"completed_diagnostic_frames":len(records),"physical_accuracy_verified":False},indent=2)+"\n")
        raise
    finally:
        frozen.correspondences=original_correspondences;frozen.extent=original_extent
        nested_prefix.record_meta=original_metadata
    new=json.loads((out/"pilot.json").read_text())
    assert new["accepted_frames"]==0 and len(records)==5 and len(new["frame_results"])==6
    for a,b in zip(old_rows,new["frame_results"]):
        for key in ("planned_left_ordinal","right_ordinal","pair_skew_ms","status","reason","stereo_supported_points","left_mask_support_fraction"):
            if a.get(key)!=b.get(key):raise RuntimeError("prior replay mismatch: "+key)
        if [x["category"] for x in a["segmentation"]]!=[x["category"] for x in b["segmentation"]]:raise RuntimeError("segmentation changed")
    result={"diagnostic_only":True,"world_vertical_known":False,"physical_accuracy_verified":False,
        "independent_fish_n":1,"prior_stereo_artifact_id":17063877901,"prior_segmentation_artifact_id":17063261314,
        "historical_accepted_frames":0,"historical_replay_verified":True,"records":records,
        "interpretation":"angle from rectified image plane; not world-horizontal elevation"}
    (out/"axis-diagnostics.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    (out/"axis-partial.json").unlink()
    print("AQT_AXIS_REPLAY_COMPLETE",json.dumps([{"frame":x["left_ordinal"],"angles":{k:v.get("angle_from_rectified_image_plane_deg") for k,v in x["variants"].items()}} for x in records]),flush=True)
if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]:retry_selftest();sys.exit(0)
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);p.add_argument("prior",type=pathlib.Path);p.add_argument("old",type=pathlib.Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    main(a.out,json.loads(a.prior.read_text()),json.loads(a.old.read_text()))
