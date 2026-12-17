"""Convert legacy COLMAP little-endian sparse binaries to text for AquaTrajectories.

Independently implemented from COLMAP's documented sparse model format.
Supports classic camera model IDs 0-10; new/unknown models fail closed.
No GPU, network, extraction, calibration or image processing is performed.
"""
import argparse
import hashlib
import json
import math
import pathlib
import shutil
import struct
import tempfile

MODELS = {
    0: ("SIMPLE_PINHOLE", 3), 1: ("PINHOLE", 4),
    2: ("SIMPLE_RADIAL", 4), 3: ("RADIAL", 5),
    4: ("OPENCV", 8), 5: ("OPENCV_FISHEYE", 8),
    6: ("FULL_OPENCV", 12), 7: ("FOV", 5),
    8: ("SIMPLE_RADIAL_FISHEYE", 4), 9: ("RADIAL_FISHEYE", 5),
    10: ("THIN_PRISM_FISHEYE", 12),
}
NAMES = ("cameras", "images", "points3D")

def take(stream, fmt):
    fmt = "<" + fmt
    n = struct.calcsize(fmt)
    b = stream.read(n)
    if len(b) != n:
        raise ValueError("truncated binary record")
    return struct.unpack(fmt, b)

def scalar(stream, fmt):
    return take(stream, fmt)[0]

def check_count(n, limit, label):
    if n > limit:
        raise ValueError(f"{label} exceeds explicit budget ({n} > {limit})")
    return n

def positive_id(i, label):
    if i == 0:
        raise ValueError(f"zero {label}")
    return i

def numbers(values):
    if any(not math.isfinite(float(x)) for x in values):
        raise ValueError("nonfinite numeric record")
    return " ".join(format(x, ".17g") for x in values)

def cstring(stream):
    buf = bytearray()
    while len(buf) < 65536:
        b = stream.read(1)
        if not b:
            raise ValueError("truncated image name")
        if b == b"\0":
            name = buf.decode("utf-8", errors="strict")
            if not name or name != name.strip() or "\n" in name or "\r" in name or "\t" in name:
                raise ValueError("unsupported image name whitespace")
            return name
        buf.extend(b)
    raise ValueError("oversized image name")

def eof(stream):
    if stream.read(1):
        raise ValueError("unexpected trailing bytes in binary file")

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()

def convert(source, output, max_bytes=512*1024**2, max_points=2_000_000,
            max_observations=20_000_000, max_images=100_000, geometry_only=False):
    source, output = pathlib.Path(source), pathlib.Path(output)
    if min(max_bytes,max_points,max_observations,max_images) < 1:
        raise ValueError("budgets must be positive")
    if output.exists():
        raise FileExistsError("output directory must not already exist")
    paths = {n: source/(n+".bin") for n in NAMES}
    for path in paths.values():
        if not path.is_file() or not 8 <= path.stat().st_size <= max_bytes:
            raise ValueError(f"missing or oversized input: {path.name}")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage = pathlib.Path(tempfile.mkdtemp(prefix=".aqt-colmap-",dir=output.parent))
    camera_ids, image_counts, point_ids = set(), {}, set()
    observations = tracks = 0
    try:
        with paths["cameras"].open("rb") as src,(stage/"cameras.txt").open("w",encoding="utf-8",newline="\n") as dst:
            for _ in range(check_count(scalar(src,"Q"),max_images,"camera count")):
                camera, model, w, h = take(src,"IiQQ")
                positive_id(camera,"camera ID")
                if camera in camera_ids or model not in MODELS or min(w,h)<1:
                    raise ValueError("duplicate camera, unknown model or invalid dimensions")
                name,k=MODELS[model]
                vals=take(src,"d"*k)
                dst.write(f"{camera} {name} {w} {h} {numbers(vals)}\n")
                camera_ids.add(camera)
            eof(src)
        with paths["images"].open("rb") as src,(stage/"images.txt").open("w",encoding="utf-8",newline="\n") as dst:
            for _ in range(check_count(scalar(src,"Q"),max_images,"image count")):
                rec=take(src,"I7dI")
                image, camera=rec[0],rec[-1]
                positive_id(image,"image ID")
                if image in image_counts or camera not in camera_ids:
                    raise ValueError("duplicate image or missing camera")
                name=cstring(src)
                n=scalar(src,"Q")
                observations+=n
                check_count(observations,max_observations,"2D observations")
                image_counts[image]=n
                dst.write(f"{image} {numbers(rec[1:8])} {camera} {name}\n")
                for j in range(n):
                    x,y,point=take(src,"ddQ")
                    if not math.isfinite(x) or not math.isfinite(y):
                        raise ValueError("nonfinite numeric observation")
                    if not geometry_only:
                        dst.write(("" if j==0 else " ")+numbers((x,y))+" "+str(-1 if point==2**64-1 else point))
                dst.write("\n")
            eof(src)
        with paths["points3D"].open("rb") as src,(stage/"points3D.txt").open("w",encoding="utf-8",newline="\n") as dst:
            for _ in range(check_count(scalar(src,"Q"),max_points,"3D points")):
                rec=take(src,"QdddBBBd")
                point=positive_id(rec[0],"point ID")
                if point in point_ids or rec[-1]<0:
                    raise ValueError("duplicate point or negative residual")
                point_ids.add(point)
                dst.write(str(point)+" "+numbers(rec[1:4])+" "+" ".join(map(str,rec[4:7]))+" "+numbers(rec[7:]))
                n=scalar(src,"Q")
                tracks+=n
                check_count(tracks,max_observations,"point track references")
                for _ in range(n):
                    image,idx=take(src,"II")
                    if image not in image_counts or idx>=image_counts[image]:
                        raise ValueError("invalid point-to-image reference")
                    if not geometry_only:
                        dst.write(f" {image} {idx}")
                dst.write("\n")
            eof(src)
        if not camera_ids or not image_counts or not point_ids:
            raise ValueError("empty camera, image or point model")
        manifest={
            "format":"legacy COLMAP binary to text",
            "source_sha256":{p.name:sha256(p) for p in paths.values()},
            "output_sha256":{n+".txt":sha256(stage/(n+".txt")) for n in NAMES},
            "counts":{"cameras":len(camera_ids),"images":len(image_counts),
                      "points":len(point_ids),"observations":observations,"track_references":tracks},
            "geometry_only":geometry_only,
            "observation_rows_retained":not geometry_only,
            "point_track_references_retained":not geometry_only,
            "physical_validation":False,
            "full_observation_bijection_checked":False,
        }
        (stage/"conversion_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
        stage.rename(output)
        return manifest
    finally:
        if stage.exists():
            shutil.rmtree(stage)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    p.add_argument("--max-bytes",type=int,default=512*1024**2)
    p.add_argument("--max-points",type=int,default=2_000_000)
    p.add_argument("--max-observations",type=int,default=20_000_000)
    p.add_argument("--max-images",type=int,default=100_000)
    p.add_argument("--geometry-only",action="store_true",help="Validate and count all source observations and track references, omit them from derivative text")
    a=p.parse_args()
    print(json.dumps(convert(a.source,a.output,a.max_bytes,a.max_points,a.max_observations,a.max_images,a.geometry_only),indent=2))

if __name__=="__main__":
    main()
