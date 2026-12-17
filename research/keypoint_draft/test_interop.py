"""Actual pinned upstream Project interoperability, synthetic images only."""
import copy,hashlib,importlib.metadata,json,math,pathlib,tempfile,sys
from PIL import Image,ImageDraw
from keypoint_draft.project import Project,default_config
from import_review import snapshot,write_bundle,digest,load,save,UPSTREAM,POINTS
from assemble_fork import assemble

def fails(fn,part):
    try:fn()
    except ValueError as e:
        assert part in str(e),str(e)
    else:raise AssertionError("invalid input accepted: "+part)
def run(out):
    direct=json.loads(importlib.metadata.distribution("keypoint-draft").read_text("direct_url.json"))
    assert direct["vcs_info"]["commit_id"]==UPSTREAM
    template=load(pathlib.Path(__file__).with_name("fish-template.json"))
    assert tuple(p["name"] for p in template["keypoints"])==POINTS
    out.mkdir(parents=True,exist_ok=False)
    P=[[[640.,0,512.,0],[0,640.,384.,0],[0,0,1.,0]],[[640.,0,512.,-76.8],[0,640.,384.,0],[0,0,1.,0]]]
    calibration=dict(P=P,width=1024,height=768,coordinate_system="rectified_pixel_centers",projection_units="m")
    save(out/"calibration.json",calibration);ch=digest(out/"calibration.json")
    reference=dict(evidence_scope="synthetic_fixture",endpoint="straight_snout_to_fork_chord",
        reference_type="independent_manual_chord",frozen_before_reference_review=True,
        specimens=[dict(specimen_id="fixture-fish",reference=dict(endpoint="straight_snout_to_fork_chord",type="independent_manual_chord",units="mm",value=198.,source_sha256=hashlib.sha256(b"synthetic reference").hexdigest()))])
    save(out/"reference.json",reference)
    bundles=[]
    with tempfile.TemporaryDirectory() as temp:
        temp=pathlib.Path(temp)
        for reviewer in ("fixture-reviewer-A","fixture-reviewer-B"):
            for cam in ("left","right"):
                root=temp/(reviewer+"-"+cam);root.mkdir()
                manifest=dict(schema_version=1,evidence_scope="synthetic_fixture",reviewer_id=reviewer,review_mode="manual_reference",
                    blinded_to_reference_and_prediction=True,coordinate_system="rectified_pixel_centers",calibration_sha256=ch,frames=[])
                delta=0 if cam=="left" else 64
                snout=512-640*.1/1.2-delta;fork=512+640*.1/1.2-delta
                for i in range(4):
                    name=f"frame-{i}.png";p=root/name
                    im=Image.new("RGB",(1024,768),(20,30,40));d=ImageDraw.Draw(im)
                    d.line((snout,384,fork,384),fill=(255,255,255),width=3)
                    d.text((10,10),f"SYNTHETIC {cam} {i}",fill=(200,200,200));im.save(p)
                    manifest["frames"].append(dict(image=name,image_sha256=digest(p),session_id="fixture-session",specimen_id="fixture-fish",
                        frame_id=str(i),camera=cam,time_ns=i*1000000000+(500000 if cam=="right" else 0),width=1024,height=768))
                cfg=default_config();cfg.update({k:template[k] for k in ("target","prompt","keypoints","estimate_occluded","report_confidence")})
                proj=Project(root,initial_config=cfg)
                for i,f in enumerate(proj.state()["frames"]):
                    view=proj.frame(f["id"])
                    # Real upstream manual edit path; do not invoke a vision provider.
                    points={k:dict(x=None,y=None,visibility="invisible") for k in POINTS}
                    points["snout_tip"]=dict(x=snout,y=384.,visibility="visible")
                    points["caudal_fork"]=dict(x=fork,y=384.,visibility="visible")
                    proj.edit(f["id"],dict(revision=view["revision"],points=points,reviewed=i<3))
                result=snapshot(root,manifest)
                assert result["planned_frames"]==4 and result["observed_landmarks"]==6
                assert len(result["rows"])==20 and sum(r["reason"]=="not_reviewed" for r in result["rows"])==5
                assert result["review_independence_authenticated"] is False
                target=out/(reviewer+"-"+cam)
                write_bundle(target,result);save(target/"manifest.json",manifest)
                bundles.append(result)
                wrong=copy.deepcopy(manifest);wrong["frames"][0]["image_sha256"]="0"*64
                fails(lambda:snapshot(root,wrong),"source hash")
    obj,res=assemble(bundles,calibration,ch,reference)
    assert res["estimated_specimens"]==1 and res["specimens"][0]["planned_frames"]==4
    assert res["specimens"][0]["accepted_frames"]==3 and abs(res["mae_mm"]-2)<1e-8
    assert res["physical_accuracy_verified"] is False and res["review_independence_authenticated"] is False
    for case in ("ai","reviewer","hash","scope","calibration","visibility","missing","time","endpoint"):
        bs=copy.deepcopy(bundles);ref=copy.deepcopy(reference)
        if case=="ai":bs[0]["review_mode"]="ai_assisted";message="AI-assisted"
        elif case=="reviewer":bs[2]["reviewer_id"]=bs[0]["reviewer_id"];message="duplicate reviewer-camera"
        elif case=="hash":bs[2]["rows"][0]["image_sha256"]="f"*64;message="disagree about source"
        elif case=="scope":bs[0]["evidence_scope"]="prospective_reviewed_data";message="scope or calibration"
        elif case=="calibration":bs[0]["calibration_sha256"]="0"*64;message="scope or calibration"
        elif case=="visibility":bs[0]["rows"][0]["visibility"]="occluded";message="inferred point"
        elif case=="missing":bs[0]["rows"].pop();message="incomplete planned"
        elif case=="time":bs[2]["rows"][0]["time_ns"]+=1;message="disagree about source"
        else:ref["endpoint"]="anatomical_total_length";message="fork chord"
        fails(lambda:assemble(bs,calibration,ch,ref),message)
    save(out/"audit-input.json",obj);save(out/"audit-result.json",res)
    save(out/"qualification.json",dict(upstream_commit=UPSTREAM,upstream_install_commit_authenticated=True,
        upstream_project_count=4,planned_stereo_pairs=4,accepted_stereo_pairs=3,synthetic_only=True,
        api_calls=0,snapshot_hash_rejections=4,assembly_rejections=9,physical_accuracy_verified=False))
    print("AQT_KEYPOINT_DRAFT_INTEROP_PASS 4 upstream projects; 3/4 synthetic pairs; 13 rejection cases",flush=True)
if __name__=="__main__":run(pathlib.Path(sys.argv[1]))
