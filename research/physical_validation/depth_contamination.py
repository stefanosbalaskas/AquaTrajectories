"""Known-truth depth contamination sensitivity; no actual fish observations.

The design is frozen independently of the inaccessible Fish 0 image prefix.
Do not use these results to retune the historical measurement acceptance gate.
"""
import argparse,csv,json,pathlib
import numpy as np
from axis_diagnostics import diagnostics
ANGLES=(0,15,45)
FRACTIONS=(0,.02,.05,.10,.20)
REPLICATES=40
N=1200
def fixture(rng,angle,contamination):
    # Prolate synthetic object, with optical tilt measured from image plane.
    a=np.deg2rad(angle)
    u=np.array([np.cos(a),0,np.sin(a)])
    v=np.array([0,1,0])
    w=np.cross(u,v)
    t=rng.uniform(-.15,.15,N)
    p=t[:,None]*u+rng.normal(0,.01,(N,1))*v+rng.normal(0,.01,(N,1))*w+[0,0,1.5]
    f=640.;b=.12
    ul=512+f*p[:,0]/p[:,2]
    vl=384+f*p[:,1]/p[:,2]
    d=f*b/p[:,2]+rng.normal(0,.15,N)
    # Structured mismatch: some foreground-mask pixels get a deeper surface disparity.
    idx=rng.choice(N,int(N*contamination),replace=False)
    d[idx]=f*b/(p[idx,2]+rng.uniform(.4,.8,len(idx)))
    z=f*b/d
    x=(ul-512)*z/f;y=(vl-384)*z/f
    reconstructed=np.column_stack((x,y,z))
    matches=np.column_stack((ul,vl,ul-d,vl))
    assert np.all((z>=.1)&(z<=3.2))
    return reconstructed,matches
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(20261217);rows=[]
    for angle in ANGLES:
        for fraction in FRACTIONS:
            for rep in range(REPLICATES):
                p,q=fixture(rng,angle,fraction)
                result=diagnostics(p,q)
                for method,r in result["variants"].items():
                    estimate=r.get("angle_from_rectified_image_plane_deg")
                    rows.append(dict(true_optical_tilt_deg=angle,contamination_fraction=fraction,replicate=rep,variant=method,
                        n=r["n"],angle_deg=estimate,absolute_angle_error_deg=None if estimate is None else abs(estimate-angle),
                        passes_historical_axis_gate=None if estimate is None else bool(estimate<=30 and (r["leading_variance_ratio"] or 0)>=3)))
    with (out/"simulation.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    summary=[]
    for angle in ANGLES:
        for fraction in FRACTIONS:
            for method in sorted({r["variant"] for r in rows}):
                rr=[r for r in rows if (r["true_optical_tilt_deg"],r["contamination_fraction"],r["variant"])==(angle,fraction,method)]
                vv=[r for r in rr if r["angle_deg"] is not None]
                summary.append(dict(true_optical_tilt_deg=angle,contamination_fraction=fraction,variant=method,n_planned=len(rr),n_estimable=len(vv),
                    median_angle_deg=float(np.median([r["angle_deg"] for r in vv])) if vv else None,
                    median_absolute_error_deg=float(np.median([r["absolute_angle_error_deg"] for r in vv])) if vv else None,
                    historical_axis_gate_pass_fraction=sum(r["passes_historical_axis_gate"] is True for r in rr)/len(rr)))
    assert len(rows)==len(ANGLES)*len(FRACTIONS)*REPLICATES*4
    (out/"summary.json").write_text(json.dumps(dict(scope="synthetic_only",seed=20261217,planned_clouds=len(ANGLES)*len(FRACTIONS)*REPLICATES,variant_evaluations=len(rows),points_per_cloud=N,summary=summary,physical_accuracy_verified=False,historical_acceptance_changed=False),indent=2,allow_nan=False)+"\n")
    print("AQT_DEPTH_CONTAMINATION_COMPLETE",len(rows),"variant evaluations",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);a=p.parse_args();run(a.out)
