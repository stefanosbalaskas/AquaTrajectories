"""Metadata-only independent data-source reconnaissance.
No automatic media download, authentication workaround, or claim of physical truth.
"""
import argparse,hashlib,json,pathlib,re,urllib.request
from urllib.error import HTTPError,URLError
CAP=2*1024**2
SOURCES=[
 ("bezierfusion_mendeley_files","https://data.mendeley.com/public-api/datasets/b249zyfswk/files?folder_id=root&version=1"),
 ("bezierfusion_datacite","https://api.datacite.org/dois/10.17632/b249zyfswk.1"),
 ("autofish_datacite_search","https://api.datacite.org/dois?query=titles.title%3AAutoFish&page%5Bsize%5D=5"),
 ("ozfish_measurement_directory","https://storage.pawsey.org.au/public/m/FDFML/labelled/measurementfiles")
]
def read(url):
    req=urllib.request.Request(url,headers={"User-Agent":"AquaTrajectories-metadata-audit","Accept":"application/json, text/html;q=0.5","Accept-Encoding":"identity"})
    with urllib.request.urlopen(req,timeout=25) as f:
        n=f.headers.get("Content-Length")
        if n is not None and int(n)>CAP:raise ValueError("published response exceeds cap")
        data=f.read(CAP+1)
        if len(data)>CAP:raise ValueError("response exceeds cap")
        return data,f.headers.get("Content-Type","")
def summarize(label,data,typ):
    row={"response_bytes":len(data),"response_sha256":hashlib.sha256(data).hexdigest(),"content_type":typ}
    try:obj=json.loads(data)
    except (ValueError,UnicodeDecodeError):
        # Record bounded filename hints only; do not treat HTML links as verified files.
        text=data.decode("utf8",errors="replace")
        row.update(status="html_or_non_json_metadata",filename_hints=sorted(set(re.findall(r"[\w.-]+\.(?:csv|zip|json|xml|cal)",text,re.I)))[:100])
        return row
    if isinstance(obj,list):
        items=obj
    elif isinstance(obj,dict) and isinstance(obj.get("data"),list):
        items=obj["data"]
    elif isinstance(obj,dict) and isinstance(obj.get("data"),dict):
        items=[obj["data"]]
    elif isinstance(obj,dict):
        items=obj.get("files",[])
    else:items=[]
    if not isinstance(items,list):raise ValueError("unexpected metadata list")
    files=[]
    for item in items[:200]:
        if not isinstance(item,dict):continue
        d=item.get("attributes",item)
        if not isinstance(d,dict):continue
        # Return source filenames and metadata only, never signed URLs or credentials.
        row0={k:d[k] for k in ("id","name","filename","size","content_type","type","checksum","doi","titles","rightsList","version") if k in d}
        if isinstance(d.get("content_details"),dict):
            row0["content_details"]={k:d["content_details"][k] for k in ("size","sha256_hash","content_type") if k in d["content_details"]}
        if row0:files.append(row0)
    row.update(status="json_metadata_received",entries_returned=len(items),entries_reported=files)
    return row
def run(out):
    rows=[]
    for label,url in SOURCES:
        row={"source":label,"url":url,"media_downloaded":False,"physical_accuracy_verified":False}
        try:
            data,typ=read(url);row.update(summarize(label,data,typ))
        except (ValueError,OSError,HTTPError,URLError) as e:
            row.update(status="blocked",error_type=type(e).__name__,reason=str(e))
        rows.append(row)
        out.write_text(json.dumps({"sources":rows,"response_cap_bytes":CAP,"reference_endpoint_authenticated":False},indent=2,allow_nan=False)+"\n")
        print("AQT_EXTERNAL_METADATA",label,row["status"],flush=True)
def selftest():
    b=b'[{"filename":"labels.zip","content_details":{"size":400,"download_url":"secret","sha256_hash":"example"}}]'
    r=summarize("fixture",b,"application/json")
    assert r["entries_reported"][0]["filename"]=="labels.zip" and "download_url" not in r["entries_reported"][0]["content_details"]
    assert summarize("fixture",b'<a href="A_lengths.csv">a</a>',"text/html")["filename_hints"]==["A_lengths.csv"]
    print("AQT_EXTERNAL_METADATA_SELFTEST_PASS")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",nargs="?",type=pathlib.Path);p.add_argument("--self-test",action="store_true");a=p.parse_args()
    if a.self_test:selftest()
    else:
        a.out.parent.mkdir(parents=True,exist_ok=True);run(a.out)
