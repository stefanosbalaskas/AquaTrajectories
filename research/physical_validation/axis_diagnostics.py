"""Diagnostic only: optical-axis angle is not world-horizontal elevation."""
import numpy as np

def summary(points,xy):
    p=np.asarray(points,float); q=np.asarray(xy,float)
    if p.ndim!=2 or p.shape[1]!=3 or q.shape!=(len(p),4) or len(p)<3 or not np.isfinite(p).all() or not np.isfinite(q).all():
        raise ValueError("invalid paired diagnostic data")
    c=p-p.mean(0);_,s,v=np.linalg.svd(c,full_matrices=False)
    if s[0]<=0:raise ValueError("degenerate point cloud")
    # Sign invariant: longitudinal axes are unoriented lines.
    a=v[0]; fraction=s*s/np.sum(s*s)
    d=q[:,0]-q[:,2]; z=p[:,2]
    ic=q[:,:2]-q[:,:2].mean(0);_,si,vi=np.linalg.svd(ic,full_matrices=False)
    return dict(n=len(p),angle_from_rectified_image_plane_deg=float(np.degrees(np.arctan2(abs(a[2]),np.hypot(a[0],a[1])))),
        abs_axis_components=np.abs(a).tolist(),axis_variance_fractions=fraction.tolist(),
        leading_variance_ratio=float((s[0]/s[1])**2) if s[1]>0 else None,
        depth_m_quantiles=np.quantile(z,[0,.05,.25,.5,.75,.95,1]).tolist(),
        disparity_px_quantiles=np.quantile(d,[0,.05,.25,.5,.75,.95,1]).tolist(),
        camera_xyz_sd_m=p.std(0).tolist(),
        image_plane_axis_from_horizontal_deg=float(np.degrees(np.arctan2(abs(vi[0,1]),abs(vi[0,0])))) if si[0]>0 else None)

def diagnostics(points,xy):
    from scipy.spatial import cKDTree
    p=np.asarray(points,float); q=np.asarray(xy,float)
    if len(p)<500:raise ValueError("diagnostic requires >=500 supported points")
    ix=np.linspace(0,len(p)-1,min(len(p),4000),dtype=int)
    p0,q0=p[ix],q[ix]
    # Frozen sensitivity variants only. No selection by manual reference or acceptance.
    lo,hi=np.quantile(p[:,2],[.05,.95]);depth=(p[:,2]>=lo)&(p[:,2]<=hi)
    # Mean distance to 16 nearest neighbors, excluding self; median + 3 scaled MAD.
    distances,_=cKDTree(p).query(p,k=17,workers=1)
    local=distances[:,1:].mean(1);med=np.median(local);mad=1.4826*np.median(np.abs(local-med))
    local_keep=local<=med+3*mad
    variants={"frozen_sample":summary(p0,q0),"all_supported":summary(p,q)}
    for name,keep in (("central_depth_90pct",depth),("neighbor_mad3_k16",local_keep)):
        variants[name]=summary(p[keep],q[keep]) if keep.sum()>=500 else {"n":int(keep.sum()),"status":"insufficient_support"}
    return {"variants":variants,"neighbor_cutoff_m":float(med+3*mad),"depth_trim_limits_m":[float(lo),float(hi)],
        "world_vertical_known":False,"physical_accuracy_verified":False,"diagnostic_only":True}

def selftest():
    rng=np.random.default_rng(20261217)
    for angle in (0,15,30,45,75,90):
        t=np.linspace(-.15,.15,1000);a=np.array([np.cos(np.deg2rad(angle)),0,np.sin(np.deg2rad(angle))])
        p=t[:,None]*a+[0.,0.,1.5]
        noise=rng.normal(0,.001,len(p));noise-=noise.mean();noise-=t*np.dot(noise,t)/np.dot(t,t)
        p[:,1]=noise
        q=np.column_stack((p[:,0]*300+512,p[:,1]*300+384,p[:,0]*300+512-30/p[:,2],p[:,1]*300+384))
        result=diagnostics(p,q)
        assert abs(result["variants"]["frozen_sample"]["angle_from_rectified_image_plane_deg"]-angle)<.01
        assert result["variants"]["all_supported"]["n"]==1000
        assert result["world_vertical_known"] is False
    # Camera Y is image vertical, not Z. A vertical line in the image plane has zero optical tilt.
    p=np.column_stack((np.zeros(1000),np.linspace(-.15,.15,1000),np.ones(1000)))
    q=np.column_stack((np.zeros(1000),p[:,1],np.full(1000,-30),p[:,1]))
    a=summary(p,q);assert a["angle_from_rectified_image_plane_deg"]<1e-8 and abs(a["image_plane_axis_from_horizontal_deg"]-90)<1e-8
    for bad in (p[:499],p*np.nan):
        try:diagnostics(bad,q[:len(bad)])
        except ValueError:pass
        else:raise AssertionError("invalid data accepted")
    print("AQT_AXIS_DIAGNOSTIC_SELFTEST_PASS: six known angles, vertical-axis distinction, two rejection tests")
if __name__=="__main__":selftest()
