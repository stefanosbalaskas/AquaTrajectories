"""Small pinned metadata audit, no video downloads and no inferred measurements."""
import argparse,csv,hashlib,io,json,math,pathlib,re,urllib.request
import numpy as np
import yaml
REF="69a365f4513c4e3fd3d634bd98c73b933ddd94c1"
ROOT="https://raw.githubusercontent.com/Caterina1996/fish_sizing/"+REF+"/paper/paper_dataset/dataset_to_zenodo/"
FILES={
    "gt_annotations_and_samples/fish_gt_measures.csv": "bcfef613e281a2c30f9858e1701624884e49423b",
    "gt_annotations_and_samples/model_tracking_annotations.json": "d5cf06619e22273cf2e1c7269f60c76a9371dd84",
    "gt_annotations_and_samples/Dataset_Summary_Dataset_A.csv": "20eaf790c768c6b6475b1092b1c2ee104ff224f0",
    "gt_annotations_and_samples/Dataset_Summary_Dataset_B.csv": "d8bfebf439a5f74fba74119a6b8c7a88c8296b6e",
    "calibrations/dataset_1/2024_11_12/left.yaml": "d7640e5f97b5e7782584e77ac78d7648e33be3ef",
    "calibrations/dataset_1/2024_11_12/right.yaml": "db5688f3812d81962caf2b64b2cb6f46ecdc7cb7",
    "calibrations/dataset_1/2024_11_28/left.yaml": "d7640e5f97b5e7782584e77ac78d7648e33be3ef",
    "calibrations/dataset_1/2024_11_28/right.yaml": "db5688f3812d81962caf2b64b2cb6f46ecdc7cb7",
    "calibrations/dataset_1/2025_05_08/left.yaml": "a901b7e901a9c04b6fc2cf27dbb00039c88bc5d8",
    "calibrations/dataset_1/2025_05_08/right.yaml": "e366a5e871dbd7cc3da2945795196ba4397eec50",
    "calibrations/dataset_2/2025_08_21/left.yaml": "b1de0623073081c66a08bf01cd652ee6b9397b27",
    "calibrations/dataset_2/2025_08_21/right.yaml": "00bf1145d9bd8e468a7fd996c23cb27b54a189b0"
}
def retrieve(name):
    req=urllib.request.Request(ROOT+name,headers={"User-Agent":"AquaTrajectories-reference-audit","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=30) as f:b=f.read(65537)
    if len(b)>65536:raise ValueError("metadata byte budget")
    git=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()
    if git!=FILES[name]:raise ValueError("source blob mismatch "+name+" computed="+git)
    return b,hashlib.sha256(b).hexdigest()
def num(s):
    v=float(s.replace(",","."))
    if not math.isfinite(v) or v<=0:raise ValueError("invalid positive number")
    return v
def rows(b):return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def main(out):
    data={};hashes={}
    for n in FILES:data[n],hashes[n]=retrieve(n)
    gt=rows(data["gt_annotations_and_samples/fish_gt_measures.csv"])
    lengths={}
    for r in gt:
        key=(r["Dataset"],r["Identifier"])
        if key in lengths:raise ValueError("duplicate physical reference")
        lengths[key]=num(r["Total_Length_cm"])
    if len(lengths)!=9:raise ValueError("unexpected physical reference count")
    candidates=[];all_counts={};excluded=[]
    for letter in ("A","B"):
        dataset="Dataset "+letter
        records=rows(data[f"gt_annotations_and_samples/Dataset_Summary_Dataset_{letter}.csv"])
        all_counts[dataset]=len(records)
        for r in records:
            if r["Dataset_Type"].strip()!="single_fish":continue
            try:
                size=num(r["Size_GB"]);nl=int(r["Num_Images_Left"]);nr=int(r["Num_Images_Right"])
                if min(nl,nr)<30:raise ValueError("insufficient frame support")
                match=re.fullmatch(r"\s*(.*?)\s*\(\s*([0-9]+(?:[.,][0-9]+)?)\s*cm\s*\)\s*",r["Fishes_Present"],flags=re.I)
                if not match:raise ValueError("unrecognized single-fish label")
                label=match.group(1).strip();truth=lengths[(dataset,label)]
                if abs(num(match.group(2))-truth)>1e-8:raise ValueError("length label disagrees with physical reference")
                calib="calibrations/dataset_"+("1" if letter=="A" else "2")+"/"+r["Date"]
                if calib+"/left.yaml" not in data or calib+"/right.yaml" not in data:raise ValueError("no date calibration")
                candidates.append({"dataset":dataset,"date":r["Date"],"source_bag_name":r["Bagfile_Name"],
                    "declared_gb":size,"left_images":nl,"right_images":nr,"physical_id":label,
                    "manual_total_length_cm":truth,"calibration_prefix":calib})
            except (ValueError,KeyError) as e:
                excluded.append({"bag":r.get("Bagfile_Name"),"reason":str(e)})
    calibrations=[]
    for prefix in sorted({n.rsplit("/",1)[0] for n in FILES if n.endswith("/left.yaml")}):
        pair=[]
        for side in ("left","right"):
            y=yaml.safe_load(data[prefix+"/"+side+".yaml"])
            def mat(key,shape):
                m=y[key];a=np.array(m["data"],float)
                if (m["rows"],m["cols"])!=shape or a.size!=math.prod(shape) or not np.isfinite(a).all():raise ValueError("bad calibration "+key)
                return a.reshape(shape)
            K=mat("camera_matrix",(3,3));R=mat("rectification_matrix",(3,3));P=mat("projection_matrix",(3,4))
            err=float(np.max(np.abs(R.T@R-np.eye(3))))
            if err>1e-5 or abs(np.linalg.det(R)-1)>1e-5 or min(K[0,0],K[1,1],P[0,0],P[1,1])<=0:raise ValueError("invalid calibration geometry")
            if not np.allclose(K[2],[0,0,1],atol=1e-8) or not np.allclose(P[2],[0,0,1,0],atol=1e-8):raise ValueError("invalid pinhole rows")
            pair.append((y,K,R,P,err))
        l,r=pair
        if (l[0]["image_width"],l[0]["image_height"])!=(r[0]["image_width"],r[0]["image_height"]):raise ValueError("stereo image dimensions differ")
        baseline=abs(float(r[3][0,3]/r[3][0,0]-l[3][0,3]/l[3][0,0]))
        if baseline<=0:raise ValueError("zero rectified baseline")
        calibrations.append({"prefix":prefix,"width":l[0]["image_width"],"height":l[0]["image_height"],
            "rectification_max_orthogonality_error":max(l[4],r[4]),"rectified_baseline_native_units":baseline,
            "independent_metric_scale_verified":False})
    annotations=json.loads(data["gt_annotations_and_samples/model_tracking_annotations.json"])
    known={key[1] for key in lengths};mapped=0;nonfish=0;unresolved=0;unrecognized={}
    for day,bags in annotations["multiple_fish_tracks"].items():
        for bag,tracks in bags.items():
            for track,label in tracks.items():
                if label is None or label=="":unresolved+=1
                elif label=="not_a_fish":nonfish+=1
                elif isinstance(label,str) and label in known:mapped+=1
                else:
                    key=str(label);unrecognized[key]=unrecognized.get(key,0)+1
    # Select smallest eligible recording per physical identity, never per frame.
    best={}
    for r in sorted(candidates,key=lambda x:(x["declared_gb"],x["source_bag_name"])):
        best.setdefault((r["dataset"],r["physical_id"]),r)
    result={"source_commit":REF,"source_sha256":hashes,"dataset_doi":"10.5281/zenodo.19408363",
        "manual_reference_fish":len(lengths),"manual_length_range_cm":[min(lengths.values()),max(lengths.values())],
        "recording_index_counts":all_counts,"eligible_single_fish_recordings":len(candidates),
        "calibration_geometry":calibrations,"mapped_upstream_track_ids":mapped,"not_a_fish_track_ids":nonfish,"unresolved_track_ids":unresolved,"unrecognized_track_labels":unrecognized,
        "smallest_candidate_per_identity":list(best.values()),"excluded_metadata_rows":excluded,
        "raw_recordings_downloaded":False,"physical_accuracy_test_executed":False,
        "qualification_note":"Selection from declared metadata only; bag availability, timestamps, calibration suitability and length endpoint need subsequent verification."}
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_FISHSIZING_METADATA_PASS",len(lengths),"physical references",len(best),"candidate identities")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    main(a.out)
