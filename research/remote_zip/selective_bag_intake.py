"""Extract only the first verified nested recording; audit actual ROS images.

No complete outer archive or nested ZIP checksum is claimed. The selected
inner member's deflate stream, CRC32 and data descriptor are checked, and
its SHA256 is recorded. Immutable version metadata is checked before/after;
Zenodo does not expose a strong HTTP validator in these responses.
"""
import argparse,hashlib,json,math,pathlib,shutil,struct,sys,tempfile,urllib.parse,zipfile,zlib
from nested_prefix import TARGETS,file_meta,inspect_prefix,probe_once,read_exact
from range_inventory import RemoteZip

EXPECTED_NAME="2024_11_12/single_fish/11_37_10/stereo_camera_images_2024-11-12-11-37-10_0_compressed.bag"
EXPECTED_BYTES=2228761641
MAX_RANGE=3*1024**3
MAX_COMPRESSED=3*1024**3
MAX_OUTPUT=2400*1024**2
BLOCK=1024**2

def extract_deflate(stream,target,expected_size,max_output=MAX_OUTPUT,max_compressed=MAX_COMPRESSED):
    if not 0<expected_size<=max_output:raise ValueError("uncompressed member exceeds declared cap")
    d=zlib.decompressobj(-15)
    crc=0;total=0;compressed=0;hashes=hashlib.sha256()
    remainder=b""
    with target.open("xb") as out:
        while not d.eof:
            chunk=stream.read(BLOCK)
            if not chunk:raise ValueError("truncated inner deflate stream")
            while chunk:
                data=d.decompress(chunk,min(BLOCK,max_output-total+1))
                if d.eof:
                    tail=d.unused_data
                else:
                    tail=d.unconsumed_tail
                consumed=len(chunk)-len(tail)
                compressed+=consumed
                if compressed>max_compressed:raise ValueError("compressed member budget exceeded")
                total+=len(data)
                if total>expected_size or total>max_output:raise ValueError("inner member exceeds expected size")
                crc=zlib.crc32(data,crc);hashes.update(data);out.write(data)
                if d.eof:
                    remainder=tail;break
                if consumed==0 and not data:raise ValueError("no deflate progress")
                chunk=tail
        if total!=expected_size:raise ValueError("inner member size mismatch")
        if len(remainder)<24:remainder+=read_exact(stream,24-len(remainder))
        # Standard descriptors may include signature and ZIP32 or ZIP64
        # sizes. Accept only a descriptor matching the bytes actually read.
        candidates=[]
        for start in ([0,4] if remainder[:4]==b"PK\x07\x08" else [0]):
            for fmt in ("<III","<IQQ"):
                n=struct.calcsize(fmt)
                if len(remainder)>=start+n:
                    c,cs,us=struct.unpack_from(fmt,remainder,start)
                    if (c,cs,us)==(crc&0xffffffff,compressed,total):
                        candidates.append((start,fmt))
        if not candidates:raise ValueError("inner ZIP data descriptor CRC/size mismatch")
    return {"uncompressed_bytes":total,"compressed_deflate_bytes":compressed,
        "crc32":f"{crc&0xffffffff:08x}","sha256":hashes.hexdigest(),
        "matching_descriptor_forms":[{"signature_bytes":a,"format":b} for a,b in candidates]}

def verify_source_record():
    # Use the same hash-verified published data intake as the metadata audit.
    sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"fishsizing_metadata"))
    from audit import retrieve,rows,num
    truth,_=retrieve("gt_annotations_and_samples/fish_gt_measures.csv")
    matches=[r for r in rows(truth) if r["Dataset"]=="Dataset A" and r["Identifier"]=="Fish 0"]
    if len(matches)!=1 or num(matches[0]["Total_Length_cm"])!=31.5:
        raise ValueError("physical reference mismatch")
    index,_=retrieve("gt_annotations_and_samples/Dataset_Summary_Dataset_A.csv")
    wanted=pathlib.PurePosixPath(EXPECTED_NAME).name
    candidates=[r for r in rows(index) if r["Bagfile_Name"].replace(",bag",".bag")==wanted]
    if len(candidates)!=1 or candidates[0]["Dataset_Type"]!="single_fish" or "Fish 0" not in candidates[0]["Fishes_Present"]:
        raise ValueError("source recording metadata mismatch")
    return {"physical_id":"Fish 0","manual_total_length_cm":31.5,
        "source_declared_recording":candidates[0]}

def audit_rosbag(path):
    from rosbags.highlevel import AnyReader
    import cv2,numpy as np
    # A bounded sample of source messages. Do not equate bag receive time
    # with independently synchronized exposure time.
    with AnyReader([path]) as reader:
        connections=[c for c in reader.connections if c.msgtype in ("sensor_msgs/msg/CompressedImage","sensor_msgs/msg/Image")]
        left=[c for c in connections if "left" in c.topic.lower()]
        right=[c for c in connections if "right" in c.topic.lower()]
        if len(left)!=1 or len(right)!=1:
            raise ValueError("expected unique left/right image streams: "+str([(c.topic,c.msgtype) for c in connections]))
        sample={left[0].id:[],right[0].id:[]}
        pixels={}
        for connection,timestamp,raw in reader.messages(connections=left+right):
            lst=sample[connection.id]
            if len(lst)>=30:
                if all(len(x)>=30 for x in sample.values()):break
                continue
            msg=reader.deserialize(raw,connection.msgtype)
            h=msg.header.stamp
            header_ns=int(h.sec)*10**9+int(h.nanosec)
            row={"record_timestamp_ns":int(timestamp),"header_timestamp_ns":header_ns}
            if not lst:
                if connection.msgtype=="sensor_msgs/msg/CompressedImage":
                    img=cv2.imdecode(np.asarray(msg.data,dtype=np.uint8),cv2.IMREAD_UNCHANGED)
                    if img is None:raise ValueError("first compressed image decode failed")
                else:
                    # Do not silently interpret an unknown raw encoding.
                    encoding=str(msg.encoding)
                    channels={"mono8":1,"bgr8":3,"rgb8":3}.get(encoding)
                    if channels is None:raise ValueError("unsupported raw image encoding "+encoding)
                    raw_array=np.asarray(msg.data,dtype=np.uint8)
                    img=raw_array.reshape(int(msg.height),int(msg.step))[:,:int(msg.width)*channels]
                    img=img.reshape(int(msg.height),int(msg.width),channels)
                if img.shape[:2]!=(1536,2048):raise ValueError("image geometry disagrees with calibration")
                pixels[connection.topic]={"shape":list(img.shape),"dtype":str(img.dtype),
                    "decoded_pixel_sha256":hashlib.sha256(img.tobytes()).hexdigest()}
            lst.append(row)
            if all(len(x)>=30 for x in sample.values()):break
        l=sample[left[0].id];r=sample[right[0].id]
        if len(l)<30 or len(r)<30:raise ValueError("insufficient initial stereo messages")
        # Prefer source header timestamps when both streams have nonzero
        # strictly increasing headers. Otherwise report record-time pairing
        # separately and do not silently claim hardware synchronization.
        header_ok=all(all(row["header_timestamp_ns"]>0 for row in x) and
            all(a["header_timestamp_ns"]<b["header_timestamp_ns"] for a,b in zip(x,x[1:])) for x in (l,r))
        key="header_timestamp_ns" if header_ok else "record_timestamp_ns"
        candidates=sorted((abs(a[key]-b[key]),i,j) for i,a in enumerate(l) for j,b in enumerate(r))
        used_l=set();used_r=set();skew=[]
        for dt,i,j in candidates:
            if dt>20_000_000:break
            if i not in used_l and j not in used_r:
                used_l.add(i);used_r.add(j);skew.append(dt/1e6)
        return {"image_topics":[{"topic":c.topic,"msgtype":c.msgtype,"messages":c.msgcount} for c in left+right],
            "first_decoded_images":pixels,"sample_per_camera":30,"pairing_basis":key,
            "max_pair_skew_ms":20,"one_to_one_pairs_within_limit":len(skew),
            "median_pair_skew_ms":float(np.median(skew)) if skew else None,
            "max_observed_pair_skew_ms":max(skew) if skew else None,
            "clock_independently_verified":False}

def run(out,after_intake=None):
    ref=verify_source_record()
    record,archive,member=TARGETS[0];meta=file_meta(record,archive)
    a=probe_once(record,archive,member);b=probe_once(record,archive,member)
    probe_transfer=a.pop("transfer_bytes")+b.pop("transfer_bytes")
    if a!=b or a["headers"][-1]["name"]!=EXPECTED_NAME or a["headers"][-1]["uncompressed_bytes"]!=EXPECTED_BYTES:
        raise ValueError("known prefix mismatch")
    url=f"https://zenodo.org/records/{record}/files/"+urllib.parse.quote(archive,safe="")+"?download=1"
    with tempfile.TemporaryDirectory(prefix="aqt-selective-bag-") as scratch:
        path=pathlib.Path(scratch)/"selected.bag"
        if shutil.disk_usage(scratch).free<MAX_OUTPUT+512*1024**2:
            raise ValueError("insufficient hosted scratch space")
        with RemoteZip(url,max_transfer=MAX_RANGE,block_size=8*1024**2,max_cache=2,
                       inventory_without_validator=True) as remote:
            with zipfile.ZipFile(remote) as z:
                info=z.getinfo(member)
                if (f"{info.CRC:08x}",info.file_size)!=(a["outer_crc32"],a["outer_uncompressed_bytes"]):
                    raise ValueError("outer member metadata changed")
                with z.open(info) as stream:
                    headers=inspect_prefix(stream)
                    h=headers[-1]
                    if headers!=a["headers"] or h["method"]!=8 or not h["data_descriptor"]:
                        raise ValueError("unsupported or changed inner member header")
                    content=extract_deflate(stream,path,EXPECTED_BYTES)
            transfer=remote.transferred;validator=remote.validator
        if meta!=file_meta(record,archive):raise ValueError("published version metadata changed")
        result={"source_record":record,"outer_archive":archive,"nested_member":member,
            "selected_member":EXPECTED_NAME,"published_file_metadata":meta,
            "repeated_prefix_match":True,"range_transfer_bytes":transfer+probe_transfer,
            "http_validator":validator,"member_integrity":content,
            "reference":ref,"whole_archive_checksum_verified":False,"outer_member_crc_verified":False,
            "physical_accuracy_test_executed":False,"raw_data_retained":False}
        # Preserve evidence that extraction succeeded even if the decoder
        # encounters a real source-schema incompatibility.
        out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        result["rosbag"]=audit_rosbag(path)
        out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
        if after_intake is not None:after_intake(path,result)
    print("AQT_FISHSIZING_SELECTIVE_STEREO_INTAKE_PASS",content["uncompressed_bytes"],"bytes")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("out",type=pathlib.Path);a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    run(a.out)
