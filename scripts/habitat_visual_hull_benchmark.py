"""Synthetic CPU scaling experiment; sphere silhouettes, not fish truth."""
import importlib.util
import pathlib
import sys
import time
import json
import platform
import numpy as np
p=pathlib.Path(__file__).resolve().parents[1]/"inst/python/habitat_visual_hull.py"
spec=importlib.util.spec_from_file_location("hull",p)
hull=importlib.util.module_from_spec(spec);spec.loader.exec_module(hull)
# Analytic ray-sphere intersection in world coordinates, with three views.
center=np.array([0.,0.,4.]);radius=.7
K=np.array([[90.,0.,63.5],[0.,90.,63.5],[0.,0.,1.]])
yy,xx=np.indices((128,128))
cam_rays=np.stack(((xx-63.5)/90,(yy-63.5)/90,np.ones_like(xx)),axis=-1)
views=[]
for origin in (np.array([-2.,0.,0.]),np.array([2.,0.,0.]),np.array([0.,2.,0.])):
    delta=center-origin
    dot=np.sum(cam_rays*delta,axis=-1)
    disc=dot**2-np.sum(cam_rays**2,axis=-1)*(np.dot(delta,delta)-radius**2)
    mask=(dot>0)&(disc>=0)
    views.append((K,np.eye(3),-origin,mask))
results=[]
lo=np.array([-1.,-1.,3.]);hi=np.array([1.,1.,5.])
for n in (16,32,64,96):
    s=2/n
    start=time.perf_counter();occ=hull.visual_hull(views,lo,hi,s)
    seconds=time.perf_counter()-start
    start=time.perf_counter();v,f=hull.boundary_mesh(occ,lo,s)
    mesh_seconds=time.perf_counter()-start
    # Compare centre membership to known analytic sphere; silhouette hull
    # may include extra volume and pixel discretization can exclude centres.
    grid=np.indices(occ.shape).transpose(1,2,3,0)
    truth=np.sum((lo+(grid+.5)*s-center)**2,axis=-1)<=radius**2
    overlap=int(np.count_nonzero(occ&truth));union=int(np.count_nonzero(occ|truth))
    assert overlap>0 and union>0
    results.append(dict(grid=n,voxels=int(occ.size),occupied=int(occ.sum()),
       hull_seconds=seconds,mesh_seconds=mesh_seconds,triangles=len(f),
       sphere_centre_iou=overlap/union,voxel_volume=float(occ.sum()*s**3),
       analytic_sphere_volume=float(4*np.pi*radius**3/3)))
pathlib.Path(sys.argv[1]).write_text(json.dumps(dict(platform=platform.platform(),
    numpy=np.__version__,synthetic=True,physical_validation=False,results=results),indent=2)+"\n")
print("AQT_VISUAL_HULL_SCALABILITY_PASS",len(results),"resolutions")
