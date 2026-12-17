"""Independent scalar cross-language verification of actual reference-derived data."""
import argparse,csv,json,math,pathlib,collections
def rows(p):
    with p.open(newline="") as f:return list(csv.DictReader(f))
def near(a,b,tol=1e-8):
    if a is None:
        if b not in ("","NA"):raise AssertionError((a,b))
        return 0.
    z=float(b)
    if not math.isfinite(z) or abs(a-z)>tol*max(1.,abs(a)):raise AssertionError((a,b))
    return abs(a-z)
def verify(temp,out):
    d=rows(temp/"tracks.csv")
    result={}
    for mode in ("all","quality"):
        key="observed" if mode=="all" else "quality_observed"
        by_id=collections.defaultdict(list);by_frame=collections.defaultdict(list)
        for r in d:by_id[r["track_id"]].append(r);by_frame[int(r["frame_index"])].append(r)
        steps={};paths={};velocity={};count=0;worst=0.
        for identity,rr in by_id.items():
            rr.sort(key=lambda r:int(r["frame_index"]));previous=None
            length=duration=0.;valid_steps=0;observed=0
            for r in rr:
                frame=int(r["frame_index"]);ok=r[key]=="TRUE"
                observed+=ok
                xy=tuple(float(r[c]) for c in ("x","y","z")) if ok else None
                t=float(r["time_s"]);dist=speed=None
                if previous and xy is not None and previous[2] is not None and frame-previous[0]==1:
                    dt=t-previous[1];dist=math.dist(xy,previous[2]);speed=dist/dt
                    length+=dist;duration+=dt;valid_steps+=1
                    velocity[(identity,frame)]=tuple((a-b)/dt for a,b in zip(xy,previous[2]))
                steps[(identity,frame)]=(dist,speed);previous=(frame,t,xy)
            paths[identity]=(length,duration,valid_steps,observed/len(rr))
        seen=set()
        for r in rows(temp/(mode+"-steps.csv")):
            k=(r["track_id"],int(r["frame_index"]))
            if k in seen:raise AssertionError("duplicate step")
            seen.add(k);dist,speed=steps[k]
            for a,b in ((dist,r["step_distance"]),(speed,r["speed"])):
                worst=max(worst,near(a,b));count+=1
        if seen!=set(steps):raise AssertionError("step support differs")
        seen=set()
        for r in rows(out/(mode+"-paths.csv")):
            k=r["track_id"];seen.add(k)
            length,duration,valid,obs=paths[k]
            for a,b in ((length,r["path_length"]),(duration,r["valid_duration_s"]),
                (valid,r["valid_steps"]),(obs,r["observed_fraction"]),
                (length/duration if duration>0 else None,r["mean_speed"])):
                worst=max(worst,near(a,b));count+=1
        if seen!=set(paths):raise AssertionError("path support differs")
        groups={}
        for frame,rr in by_frame.items():
            pts=[tuple(float(r[c]) for c in ("x","y","z")) for r in rr if r[key]=="TRUE"]
            nearest=None
            if len(pts)>1:
                nearest=sum(min(math.dist(x,y) for j,y in enumerate(pts) if i!=j) for i,x in enumerate(pts))/len(pts)
            unit=[]
            for r in rr:
                v=velocity.get((r["track_id"],frame))
                if v and math.hypot(*v)>0:
                    norm=math.hypot(*v);unit.append(tuple(x/norm for x in v))
            pol=math.hypot(*(sum(v[i] for v in unit)/len(unit) for i in range(3))) if len(unit)>1 else None
            groups[frame]=(len(pts),nearest,pol)
        origin=min(by_frame);seen=set()
        for r in rows(temp/(mode+"-groups.csv")):
            frame=origin+round(float(r["time_s"])*30)
            if frame in seen:raise AssertionError("duplicate group")
            seen.add(frame)
            for a,b in zip(groups[frame],(r["n_visible"],r["mean_nearest_neighbor"],r["polarization"])):
                worst=max(worst,near(a,b));count+=1
        if seen!=set(groups):raise AssertionError("group support differs")
        result[mode]={"scalar_comparisons_including_missingness":count,"maximum_absolute_numerical_difference":worst,
            "source_track_ids":len(by_id),"dense_frame_rows":len(d)}
    (out/"downstream-parity.json").write_text(json.dumps(result,indent=2)+"\n")
    print("AQT_AQUAPOSE_R_PYTHON_PARITY_PASS",sum(x["scalar_comparisons_including_missingness"] for x in result.values()),"comparisons")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("temp",type=pathlib.Path);p.add_argument("out",type=pathlib.Path);a=p.parse_args();verify(a.temp,a.out)
