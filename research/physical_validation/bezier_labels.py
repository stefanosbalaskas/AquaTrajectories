"""Audit all published dataset2 label members against documented normalized schema.
No metric inference from JPEG depth or image-plane curves."""
import argparse,collections,hashlib,json,math,pathlib,sys,zipfile
from bezier_inventory import source,RetryZip,EXPECTED_SIZE,EXPECTED_SHA,FILE_ID,CAP
def parse(text):
    rows=[]
    for line in text.splitlines():
        if not line.strip():continue
        fields=line.split()
        if len(fields)!=13:raise ValueError(f"expected 13 fields, observed {len(fields)}")
        v=[float(x) for x in fields]
        if not all(math.isfinite(x) for x in v):raise ValueError("nonfinite annotation")
        if v[0]<0 or not v[0].is_integer():raise ValueError("invalid class")
        if not all(0<=x<=1 for x in v[1:]) or min(v[3:5])<=0:raise ValueError("invalid normalized coordinates or box dimensions")
        rows.append(v)
    return rows
def audit(remote):
    with zipfile.ZipFile(remote) as z:
        groups={k:{} for k in ("images","depth","labels")}
        opaque_rows=0;opaque_columns=[{"min":None,"max":None,"integer_count":0,"count":0} for _ in range(17)]
        other=[]
        names=set()
        for x in z.infolist():
            p=pathlib.PurePosixPath(x.filename)
            if p.is_absolute() or ".." in p.parts or "\\" in x.filename or x.filename in names:raise ValueError("unsafe or duplicate path")
            names.add(x.filename)
            if x.is_dir():continue
            if len(p.parts)==3 and p.parts[0]=="dataset2" and p.parts[1] in ("rbg","images","depth","labels"):
                g=groups["images" if p.parts[1]=="rbg" else p.parts[1]]
                if p.stem in g:raise ValueError("duplicate stem")
                g[p.stem]=x
            else:other.append(x.filename)
        keys=set(groups["labels"]);records=[];classes=collections.Counter();fields=collections.Counter()
        for stem,x in sorted(groups["labels"].items()):
            row={"stem":stem,"path":x.filename,"status":"invalid"}
            if x.flag_bits&1 or x.file_size>128*1024:raise ValueError("unsafe label size or encryption")
            with z.open(x) as f:b=f.read(128*1024+1)
            if len(b)!=x.file_size:raise ValueError("label size mismatch")
            row.update(sha256=hashlib.sha256(b).hexdigest(),member_crc_verified=True,bytes=len(b))
            try:
                s=b.decode("utf8")
                fields.update(len(l.split()) for l in s.splitlines() if l.strip())
                # A 17-field record is undocumented by the publisher. Report only
                # numeric column properties; never infer coordinates or visibility.
                for line in s.splitlines():
                    parts=line.split()
                    if len(parts)!=17:continue
                    values=[float(q) for q in parts]
                    if not all(math.isfinite(q) for q in values):continue
                    opaque_rows+=1
                    for stat,q in zip(opaque_columns,values):
                        stat["min"]=q if stat["min"] is None else min(stat["min"],q)
                        stat["max"]=q if stat["max"] is None else max(stat["max"],q)
                        stat["count"]+=1;stat["integer_count"]+=int(q.is_integer())
                v=parse(s)
                row.update(status="valid",instances=len(v),paired_image=stem in groups["images"],paired_depth=stem in groups["depth"])
                classes.update(str(int(a[0])) for a in v)
            except (ValueError,UnicodeDecodeError) as e:row["reason"]=str(e)
            records.append(row)
        valid=[r for r in records if r["status"]=="valid"]
        return {"member_counts":{k:len(v) for k,v in groups.items()},"other_members":other,
            "exact_stem_join":keys==set(groups["images"])==set(groups["depth"]),
            "valid_label_files":len(valid),"invalid_label_files":len(records)-len(valid),
            "valid_instances":sum(r["instances"] for r in valid),"class_counts":dict(classes),"observed_row_field_counts":dict(fields),
            "opaque_17_field_finite_rows":opaque_rows,"opaque_17_field_column_statistics":opaque_columns,
            "opaque_17_field_semantics_verified":False,"documented_schema_fields":13,
            "records":records,"metric_calibration_verified":False,"physical_reference_verified":False}
def main(out):
    result={"dataset_doi":"10.17632/b249zyfswk.1","file_id":FILE_ID,"published_sha256":EXPECTED_SHA,"whole_file_sha256_verified":False,
        "raw_images_downloaded":False,"physical_accuracy_verified":False,"range_cap":CAP}
    try:
        url,before=source()
        with RetryZip(url,max_transfer=CAP,block_size=256*1024,max_cache=8,inventory_without_validator=True) as remote:
            try:
                if remote.length!=EXPECTED_SIZE:raise ValueError("source size mismatch")
                result.update(audit(remote),status="audit_completed",validator=remote.validator)
            finally:result.update(attempted_range_bytes=remote.attempted_bytes,range_transfer_bytes=remote.transferred,retries=remote.retries)
        _,after=source();result.update(publisher_identity_rechecked=True,metadata_response_same=before==after)
    except Exception as e:result.update(status="blocked",error_type=type(e).__name__,reason=str(e))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_BEZIER_LABEL_AUDIT",result["status"],"valid",result.get("valid_label_files"),"invalid",result.get("invalid_label_files"),"instances",result.get("valid_instances"),flush=True)
def selftest():
    v="0 .5 .5 .4 .2 .3 .5 .4 .5 .6 .5 .7 .5"
    assert len(parse(v))==1 and len(parse(v+"\n"+v))==2
    for bad in (v+" 1",v.replace(".3","1.3"),v.replace(".3","nan"),v.replace("0 ","0.5 ",1)):
        try:parse(bad)
        except ValueError:pass
        else:raise AssertionError("invalid row accepted")
    import io
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z:
        z.writestr("dataset2/rbg/a.jpg",b"fixture");z.writestr("dataset2/depth/a.jpg",b"fixture")
        z.writestr("dataset2/labels/a.txt"," ".join(["0"]+["0.5"]*16))
    a=audit(b)
    assert a["exact_stem_join"] and a["opaque_17_field_finite_rows"]==1 and a["invalid_label_files"]==1
    assert a["opaque_17_field_semantics_verified"] is False
    print("AQT_BEZIER_LABEL_SELFTEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",nargs="?",type=pathlib.Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:selftest()
    else:main(a.out)
