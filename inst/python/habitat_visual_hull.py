"""Bounded multiview silhouette visual hull in a declared metric frame.

Requires NumPy. Uses reviewed binary masks and calibrated undistorted pinhole
camera matrices in a common frame. No refraction, synchronization, identity,
segmentation, or biological validation is inferred. Voxel boundary mesh is
an approximation, not an anatomically complete surface.
"""
import argparse
import hashlib
import json
import math
import pathlib
import tempfile
import numpy as np


def sha(path):
    h = hashlib.sha256()
    with pathlib.Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def camera(K, R, t, mask):
    K, R, t = (np.asarray(x, dtype=float) for x in (K, R, t))
    mask = np.asarray(mask)
    if K.shape != (3, 3) or R.shape != (3, 3) or t.shape != (3,):
        raise ValueError("invalid camera matrix shapes")
    if not all(np.isfinite(x).all() for x in (K, R, t)):
        raise ValueError("nonfinite camera")
    if not np.allclose(K[2], [0, 0, 1], atol=1e-10, rtol=0) or K[0, 0] <= 0 or K[1, 1] <= 0 or abs(K[1, 0]) > 1e-10:
        raise ValueError("expected calibrated pinhole intrinsics")
    if not np.allclose(R.T @ R, np.eye(3), atol=1e-8, rtol=0) or abs(np.linalg.det(R)-1) > 1e-8:
        raise ValueError("expected proper camera rotation")
    if mask.ndim != 2 or not mask.size or mask.size > 16_000_000 or mask.dtype != np.bool_:
        raise ValueError("expected bounded boolean silhouette mask")
    return K, R, t, mask


def visual_hull(views, lower, upper, voxel, max_voxels=2_000_000,
                max_projections=20_000_000, chunk=32768):
    """Intersect all view silhouettes at voxel centres, outside views rejected."""
    if len(views) < 2:
        raise ValueError("at least two distinct calibrated views required")
    views = [camera(*v) for v in views]
    centres = [-R.T @ t for K,R,t,m in views]
    if min(np.linalg.norm(a-b) for i,a in enumerate(centres) for b in centres[i+1:]) < 1e-8:
        raise ValueError("duplicate camera centres")
    lo, hi = np.asarray(lower,float), np.asarray(upper,float)
    if lo.shape != (3,) or hi.shape != (3,) or not np.isfinite(np.r_[lo,hi]).all() or np.any(hi<=lo):
        raise ValueError("invalid spatial bounds")
    if not math.isfinite(voxel) or voxel <= 0 or chunk < 1:
        raise ValueError("invalid voxel or chunk size")
    # Require integer voxel counts: no silently enlarged or truncated domain.
    counts = (hi-lo)/voxel
    rounded = np.rint(counts)
    if not np.isfinite(counts).all() or not np.allclose(counts,rounded,atol=1e-8,rtol=0) or np.any(rounded < 1) or np.any(rounded>max_voxels):
        raise ValueError("bounds must span integer bounded voxel counts")
    shape = tuple(int(x) for x in rounded)
    n = math.prod(shape)
    if n > max_voxels or n*len(views) > max_projections:
        raise ValueError("voxel/projection budget exceeded")
    occupied = np.zeros(n,dtype=bool)
    for start in range(0,n,chunk):
        ids=np.arange(start,min(start+chunk,n))
        ijk=np.column_stack(np.unravel_index(ids,shape))
        pts=lo+(ijk+.5)*voxel
        keep=np.ones(len(ids),dtype=bool)
        for K,R,t,mask in views:
            active=np.flatnonzero(keep)
            if not active.size:
                break
            c=pts[active] @ R.T+t
            front=c[:,2]>1e-9
            accepted=np.zeros(len(active),dtype=bool)
            ii=np.flatnonzero(front)
            if ii.size:
                uv=c[ii] @ K.T
                uv=uv[:,:2]/uv[:,2,None]
                # Integer coordinates denote pixel centres; ties round upward.
                u,v=uv[:,0],uv[:,1]
                h,w=mask.shape
                inside=np.isfinite(u)&np.isfinite(v)&(u>=-.5)&(u<w-.5)&(v>=-.5)&(v<h-.5)
                j=np.flatnonzero(inside)
                if j.size:
                    px=np.floor(u[j]+.5).astype(np.int64)
                    py=np.floor(v[j]+.5).astype(np.int64)
                    accepted[ii[j]]=mask[py,px]
            keep[active]=accepted
        occupied[ids]=keep
    return occupied.reshape(shape)


# Outward-oriented quad corners on the integer voxel lattice.
FACES=(
 ((-1,0,0),((0,0,0),(0,0,1),(0,1,1),(0,1,0))),
 ((1,0,0),((1,0,0),(1,1,0),(1,1,1),(1,0,1))),
 ((0,-1,0),((0,0,0),(1,0,0),(1,0,1),(0,0,1))),
 ((0,1,0),((0,1,0),(0,1,1),(1,1,1),(1,1,0))),
 ((0,0,-1),((0,0,0),(0,1,0),(1,1,0),(1,0,0))),
 ((0,0,1),((0,0,1),(1,0,1),(1,1,1),(0,1,1))),
)


def boundary_mesh(occupied, lower, voxel, max_faces=1_000_000):
    occupied=np.asarray(occupied)
    if occupied.ndim!=3 or occupied.dtype!=np.bool_:
        raise ValueError("expected 3D boolean occupancy")
    lo=np.asarray(lower,float)
    if lo.shape!=(3,) or not np.isfinite(lo).all() or not math.isfinite(voxel) or voxel<=0:
        raise ValueError("invalid mesh frame")
    vertices=[];faces=[];index={}
    pad=np.pad(occupied,1)
    for delta,corners in FACES:
        slices=tuple(slice(1+d,1+d+n) for d,n in zip(delta,occupied.shape))
        exposed=occupied & ~pad[slices]
        for q in np.argwhere(exposed):
            if len(faces)+2>max_faces:
                raise ValueError("mesh triangle budget exceeded")
            ids=[]
            for corner in corners:
                key=tuple(int(x)+y for x,y in zip(q,corner))
                if key not in index:
                    index[key]=len(vertices)
                    vertices.append(lo+voxel*np.asarray(key))
                ids.append(index[key])
            faces.extend(((ids[0],ids[1],ids[2]),(ids[0],ids[2],ids[3])))
    return np.asarray(vertices,float).reshape(-1,3),np.asarray(faces,np.int64).reshape(-1,3)


def run(config_path,output):
    config_path=pathlib.Path(config_path).resolve()
    cfg=json.loads(config_path.read_text(encoding="utf-8"))
    output=pathlib.Path(output)
    if output.exists():
        raise FileExistsError("output must not already exist")
    if cfg["units"] not in ("m","cm") or not cfg["coordinate_frame"] or not cfg["fish_id"] or not cfg["frame_id"]:
        raise ValueError("explicit units, frame and reviewed identity required")
    if cfg["projection_model"]!="undistorted_pinhole":
        raise ValueError("no refraction or distortion correction is inferred")
    inputs={"config":sha(config_path)}
    views=[]
    ids=set()
    times=[]
    for v in cfg["views"]:
        if not v["camera_id"] or v["camera_id"] in ids:
            raise ValueError("duplicate camera ID")
        ids.add(v["camera_id"])
        times.append(float(v["aligned_time_s"]))
        path=(config_path.parent/v["mask_npy"]).resolve()
        if path.stat().st_size>32*1024**2:
            raise ValueError("mask byte budget exceeded")
        inputs[v["camera_id"]]=sha(path)
        # Memory-map first; object arrays and oversized shapes fail closed.
        mask=np.load(path,allow_pickle=False,mmap_mode="r")
        views.append(camera(v["K"],v["R_w2c"],v["t_w2c"],mask))
    tol=float(cfg["max_skew_s"])
    if not times or not all(math.isfinite(x) for x in times) or not math.isfinite(tol) or tol<0 or max(times)-min(times)>tol:
        raise ValueError("aligned camera timestamps exceed declared tolerance")
    occ=visual_hull(views,cfg["lower"],cfg["upper"],float(cfg["voxel"]))
    vertices,faces=boundary_mesh(occ,cfg["lower"],float(cfg["voxel"]))
    with tempfile.TemporaryDirectory(prefix=".aqt-hull-",dir=output.parent) as tmp:
        stage=pathlib.Path(tmp)/"result";stage.mkdir()
        np.save(stage/"occupancy.npy",occ,allow_pickle=False)
        with (stage/"hull.obj").open("w",encoding="ascii",newline="\n") as out:
            out.write("# Voxelized visual hull; not a measured fish surface\n")
            for p in vertices:out.write("v "+" ".join(format(float(x),".17g") for x in p)+"\n")
            for t in faces:out.write("f "+" ".join(str(int(x)+1) for x in t)+"\n")
        # A cropped hull touches the domain boundary and is not complete.
        touches=bool(any(np.take(occ,k,axis=a).any() for a in range(3) for k in (0,-1)))
        manifest={"source_sha256":inputs,"coordinate_frame":cfg["coordinate_frame"],
            "fish_id":cfg["fish_id"],"frame_id":cfg["frame_id"],"units":cfg["units"],
            "lower":cfg["lower"],"upper":cfg["upper"],"voxel":cfg["voxel"],
            "grid_shape":list(occ.shape),"occupied_voxels":int(occ.sum()),
            "voxel_volume_estimate":float(occ.sum()*float(cfg["voxel"])**3),
            "vertices":len(vertices),"triangles":len(faces),"domain_boundary_touched":touches,
            "projection_model":"undistorted_pinhole","clock_verified":False,
            "identity_verified":False,"physical_validation":False,
            "output_sha256":{p.name:sha(p) for p in stage.iterdir()}}
        (stage/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
        if output.exists():raise FileExistsError("output appeared during processing")
        stage.rename(output)
    return manifest


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config");p.add_argument("output")
    a=p.parse_args()
    print(json.dumps(run(a.config,a.output),indent=2))
