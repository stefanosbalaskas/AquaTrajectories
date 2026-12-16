"""Known-answer rectified geometry fixture for native R DLT adapter."""
import pathlib,csv,json,sys
import numpy as np
from geometry import extent
work,out=map(pathlib.Path,sys.argv[1:]);work.mkdir();out.mkdir()
P1=np.array([[700.,0.,500.,0.],[0.,700.,350.,0.],[0.,0.,1.,0.]])
P2=P1.copy();P2[0,3]=-84.
i=np.arange(1000)
p=np.column_stack((np.linspace(-.15,.15,1000),.001*np.sin(i),1+.001*np.cos(i)))
h=np.column_stack((p,np.ones(len(p))))
a=h@P1.T;b=h@P2.T
a=a[:,:2]/a[:,2,None];b=b[:,:2]/b[:,2,None]
with (work/"matches.csv").open("w",newline="") as s:
    w=csv.writer(s);w.writerow(["frame","u1","v1","u2","v2","x","y","z"])
    w.writerows((0,*aa,*bb,*pp) for aa,bb,pp in zip(a,b,p))
(work/"projections.json").write_text(json.dumps([P1.tolist(),P2.tolist()]))
r=extent(p);r.update(status="accepted",planned_left_ordinal=0)
(out/"pilot.json").write_text(json.dumps({"frame_results":[r]}))
