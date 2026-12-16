"""Audit AquaPose's published real-video reference output without running its models.

The versioned Zenodo archive is downloaded to temporary runner storage. All
manifest entries are streamed and verified, but videos and weights are not
extracted or redistributed. Only aggregate analysis and hashes are published.
No independent physical truth or new GPU inference is claimed.
"""
import argparse
import hashlib
import json
import pathlib
import re
import stat
import tempfile
import zipfile
import h5py
import numpy as np

MAX_ARCHIVE=300*1024**2
MAX_EXPANDED=800*1024**2
MAX_MEMBER=300*1024**2
MAX_H5_ELEMENTS=2_000_000

def sha_stream(stream):
    h=hashlib.sha256()
    for b in iter(lambda:stream.read(1024*1024),b""):h.update(b)
    return h.hexdigest()

def safe_name(name):
    p=pathlib.PurePosixPath(name)
    if p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name or not p.parts:
        raise ValueError(f"unsafe archive member: {name}")
    return str(p)

def verify_archive(path):
    if not 0<path.stat().st_size<=MAX_ARCHIVE:raise ValueError("archive size budget")
    with zipfile.ZipFile(path) as z:
        members={}
        total=0
        for i in z.infolist():
            n=safe_name(i.filename)
            if stat.S_ISLNK(i.external_attr>>16):raise ValueError("symlink member")
            if i.is_dir():continue
            if n in members:raise ValueError("duplicate member")
            total+=i.file_size
            if i.file_size>MAX_MEMBER or total>MAX_EXPANDED:raise ValueError("expanded budget")
            members[n]=i
        manifests=[n for n in members if pathlib.PurePosixPath(n).name=="checksums.sha256"]
        if len(manifests)!=1:raise ValueError("expected one checksum manifest")
        m=manifests[0]
        if members[m].file_size>65536:raise ValueError("manifest budget")
        root=pathlib.PurePosixPath(m).parent
        verified={}
        for line in z.read(m).decode("utf-8").splitlines():
            if not line.strip():continue
            match=re.fullmatch(r"([a-fA-F0-9]{64})\s+[* ]?(.+)",line)
            if not match:raise ValueError("malformed checksum row")
            digest,rel=match.groups()
            n=safe_name(str(root/safe_name(rel)))
            if n not in members or n in verified or n==m:raise ValueError("manifest/member mismatch")
            with z.open(n) as stream:actual=sha_stream(stream)
            if actual!=digest.lower():raise ValueError("checksum mismatch: "+n)
            verified[n]=actual
        if set(verified)!=set(members)-{m}:raise ValueError("manifest coverage mismatch")
        h5=[n for n in verified if "reference_outputs" in pathlib.PurePosixPath(n).parts and pathlib.PurePosixPath(n).name=="midlines.h5"]
        if len(h5)!=1:
            raise ValueError("expected one unsmoothed reference midlines.h5; available HDF5: "+str([n for n in verified if n.endswith(".h5")]))
        with tempfile.TemporaryDirectory() as d:
            hpath=pathlib.Path(d)/"midlines.h5"
            with z.open(h5[0]) as src,hpath.open("wb") as dst:
                for block in iter(lambda:src.read(1024*1024),b""):dst.write(block)
            result=audit_h5(hpath)
        with path.open("rb") as stream:archive_sha=sha_stream(stream)
        return {"dataset_doi":"10.5281/zenodo.22264079","archive_sha256":archive_sha,
                "verified_members":len(verified),"expanded_bytes":total,"member_sha256":verified,
                "reference_h5_member":h5[0],"reference":result,"new_inference_executed":False,
                "independent_physical_validation":False,"raw_data_retained":False}

def audit_h5(path):
    with h5py.File(path,"r") as f:
        g=f["midlines"]
        arrays={}
        for key in ("fish_id","frame_index","points","n_cameras","mean_residual","is_low_confidence"):
            if not isinstance(g.get(key,getlink=True),h5py.HardLink):raise ValueError("nonlocal dataset link")
            ds=g[key]
            if not isinstance(ds,h5py.Dataset) or ds.size>MAX_H5_ELEMENTS or ds.dtype.kind not in "biuf":raise ValueError("invalid or over-budget dataset "+key)
            if ds.is_virtual or ds.external:raise ValueError("external dataset")
            arrays[key]=ds[:]
    ids=arrays["fish_id"];frames=arrays["frame_index"];p=arrays["points"]
    if ids.ndim!=2 or ids.dtype.kind not in "iu" or frames.shape!=(ids.shape[0],) or frames.dtype.kind not in "iu" or np.any(np.diff(frames.astype(np.int64))<=0):
        raise ValueError("identity/frame schema")
    if p.ndim!=4 or p.shape[:2]!=ids.shape or p.shape[-1]!=3 or p.shape[2]<2:raise ValueError("point schema")
    for k in ("n_cameras","mean_residual","is_low_confidence"):
        if arrays[k].shape!=ids.shape:raise ValueError("quality shape mismatch "+k)
    present=ids>=0
    duplicates=sum(len(set(row[row>=0]))!=int((row>=0).sum()) for row in ids)
    complete=present & np.isfinite(p).all(axis=(2,3))
    residual=arrays["mean_residual"][present]
    residual=residual[np.isfinite(residual)]
    cameras=arrays["n_cameras"][present]
    cameras=cameras[np.isfinite(cameras)]
    if not complete.any() or not residual.size or not cameras.size:raise ValueError("empty valid reference support")
    lengths=np.linalg.norm(np.diff(p[complete].astype(float),axis=1),axis=2).sum(axis=1)
    per_frame=present.sum(axis=1)
    by_id=[]
    for identity in np.unique(ids[present]):
        ix=ids==identity
        valid=ix & complete
        seq=np.flatnonzero(valid.any(axis=1))
        by_id.append({"source_fish_id":int(identity),"present_frames":int(ix.sum()),
                      "complete_point_slots":int(valid.sum()),
                      "adjacent_source_frame_pairs":int((np.diff(frames[seq])==1).sum())})
    return {"frames":int(len(frames)),"slots_per_frame":int(ids.shape[1]),"keypoints_per_midline":int(p.shape[2]),
            "present_slots":int(present.sum()),"total_slots":int(ids.size),
            "complete_point_slots":int(complete.sum()),"duplicate_identity_frames":int(duplicates),
            "unique_source_identities":len(by_id),"per_identity_support":by_id,
            "median_reprojection_residual_px":float(np.median(residual)),
            "p95_reprojection_residual_px":float(np.quantile(residual,.95)),
            "median_contributing_cameras":float(np.median(cameras)),
            "low_confidence_present_slots":int(np.count_nonzero(arrays["is_low_confidence"][present])),
            "fish_per_frame_min":int(per_frame.min()),"fish_per_frame_median":float(np.median(per_frame)),
            "fish_per_frame_max":int(per_frame.max()),
            "midline_polyline_length_native_units_median":float(np.median(lengths)),
            "length_interpretation":"source-derived polyline, not independently measured biological length",
            "identity_interpretation":"upstream algorithm IDs, not manually verified individuals"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=pathlib.Path);p.add_argument("output",type=pathlib.Path)
    a=p.parse_args()
    if a.output.exists():raise FileExistsError(a.output)
    result=verify_archive(a.archive)
    a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_AQUAPOSE_REFERENCE_AUDIT_PASS",result["reference"]["present_slots"],"source-derived fish-frame slots")
