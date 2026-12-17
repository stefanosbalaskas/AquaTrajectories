"""Audit downloaded OceanXL public data; extract only bounded COLMAP triples.

A full archive MD5 check precedes selective extraction. No imagery, biological
reference truth or metric scale is inferred. No extracted data are published.
"""
import argparse
import hashlib
import json
import pathlib
import shutil
import stat
import zipfile
import sys

DATASETS = {
    "Abyssal": ("b265eb763ca043f66b7fa226e0bc2a7d", ("ISRO", "KWAJ")),
    "OceanXplore": ("7c7d173f032fa03859a1156e7e241314", ("Komodo","Amirantes1","Amirantes2")),
}
PARTS=("cameras","images","points3D")
def hash_file(path, algo):
    h=hashlib.new(algo)
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):h.update(chunk)
    return h.hexdigest()
def audit(dataset,archive,output,max_extract=2*1024**3):
    md5,scenes=DATASETS[dataset]
    if hash_file(archive,"md5")!=md5:raise ValueError("published MD5 mismatch")
    output.mkdir()
    manifest={"dataset":dataset,"archive_md5":md5,"archive_sha256":hash_file(archive,"sha256"),
      "archive_bytes":archive.stat().st_size,"expected_scenes":list(scenes),"models":[],
      "physical_validation":False,"animal_identity_validation":False}
    with zipfile.ZipFile(archive) as z:
        info=z.infolist();names=set();groups={}
        for i in info:
            name=i.filename
            p=pathlib.PurePosixPath(name)
            if name in names or p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name or stat.S_ISLNK(i.external_attr>>16):
                raise ValueError("unsafe or duplicate archive member")
            names.add(name)
            if not i.is_dir() and p.stem in PARTS and p.suffix in (".bin",".txt"):
                groups.setdefault((str(p.parent),p.suffix),{})[p.stem]=i
        manifest["archive_members"]=len(info)
        total=0
        for scene in scenes:
            candidates=[(key,items) for key,items in groups.items()
                        if scene.casefold() in [x.casefold() for x in pathlib.PurePosixPath(key[0]).parts]
                        and set(items)==set(PARTS)]
            if not candidates:raise ValueError("No complete COLMAP triple for "+scene)
            # Prefer train, then val, then another complete model; never guess across scenes.
            def order(item):
                parts=pathlib.PurePosixPath(item[0][0]).parts
                return (0 if "train" in parts else 1 if "val" in parts else 2,item[0])
            (prefix,ext),members=sorted(candidates,key=order)[0]
            target=output/scene/"source";target.mkdir(parents=True)
            record={"scene":scene,"prefix":prefix,"format":ext,"source_files":{}}
            for part in PARTS:
                i=members[part];total+=i.file_size
                if i.file_size>512*1024**2 or total>max_extract:
                    raise ValueError("COLMAP extraction budget exceeded")
                dst=target/(part+ext)
                with z.open(i) as src,dst.open("wb") as out:
                    shutil.copyfileobj(src,out,length=1024*1024)
                record["source_files"][dst.name]={"bytes":dst.stat().st_size,"sha256":hash_file(dst,"sha256")}
            manifest["models"].append(record)
    (output/"archive_audit.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("AQT_REAL_ARCHIVE_MD5_PASS",dataset,len(manifest["models"]),"scenes")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset",choices=DATASETS);p.add_argument("archive",type=pathlib.Path)
    p.add_argument("output",type=pathlib.Path)
    a=p.parse_args();audit(a.dataset,a.archive,a.output)
