"""Independent rectified stereo support and robust longitudinal extent.
Not a manual anatomical landmark measurement or validation of refraction.
"""
import numpy as np

def correspondences(dl,dr,ml,mr,P1,P2):
    if dl.shape!=dr.shape or dl.shape!=ml.shape or ml.shape!=mr.shape:
        raise ValueError("inconsistent image arrays")
    if ml.dtype!=bool or mr.dtype!=bool:raise ValueError("boolean masks required")
    f=float(P1[0,0]);cx=float(P1[0,2]);cy=float(P1[1,2])
    if not (np.allclose(P1[:,:3],P2[:,:3],atol=1e-8,rtol=0) and
        np.allclose(P1[:,3],0,atol=1e-8,rtol=0) and
        np.allclose(P2[1:,3],0,atol=1e-8,rtol=0) and
        np.allclose(P1[2],[0,0,1,0],atol=1e-8,rtol=0) and
        abs(P1[1,1]-f)<1e-8 and f>0 and P2[0,3]<0):
        raise ValueError("unsupported rectified stereo projection matrices")
    baseline=-float(P2[0,3])/f
    yy,xx=np.where(ml & np.isfinite(dl) & (dl>0))
    d=dl[yy,xx].astype(float)
    ur=xx-d
    inside=(ur>=0)&(ur<=ml.shape[1]-1)
    yy,xx,d,ur=yy[inside],xx[inside],d[inside],ur[inside]
    rr=np.rint(ur).astype(int);reverse=dr[yy,rr]
    z=f*baseline/d
    keep=mr[yy,rr]&np.isfinite(reverse)&(reverse<0)&(np.abs(d+reverse)<=1.5)&(z>=.1)&(z<=3.2)
    yy,xx,d,ur,z=yy[keep],xx[keep],d[keep],ur[keep],z[keep]
    points=np.column_stack(((xx-cx)*z/f,(yy-cy)*z/f,z))
    matches=np.column_stack((xx,yy,ur,yy))
    return points,matches

def extent(points):
    if points.ndim!=2 or points.shape[1]!=3 or len(points)<500 or not np.isfinite(points).all():
        raise ValueError("insufficient finite stereo support")
    centered=points-points.mean(axis=0)
    _,s,v=np.linalg.svd(centered,full_matrices=False)
    if s[1]<=0 or s[0]/s[1]<np.sqrt(3):raise ValueError("ambiguous longitudinal axis")
    angle=np.degrees(np.arcsin(np.clip(abs(v[0,2]),0,1)))
    if angle>30:raise ValueError("longitudinal axis exceeds 30 degree elevation")
    t=centered@v[0]
    q=np.quantile(t,[.01,.99])
    return {"extent_cm":float(100*(q[1]-q[0])),"elevation_deg":float(angle),
        "longitudinal_variance_ratio":float((s[0]/s[1])**2),
        "points":int(len(points))}
