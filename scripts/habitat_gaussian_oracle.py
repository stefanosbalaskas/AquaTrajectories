"""Independent scalar CPU Gaussian image oracle (standard library only).

Generates non-axis-aligned anisotropic splats, evaluates real SH through
associated-Legendre recursion and computes screen covariance from projected
principal axes. Compares every RGB sample after actual R PNG encoding.
Not an upstream CUDA parity test.
"""
import csv
import json
import math
import pathlib
import sys
import time

W,H=19,17
FX,FY,CX,CY=12.,10.,9.,8.
T=(.15,-.1,.2)
CUTOFF=3.
BG=(.08,.12,.17)
G=[
    dict(p=(-.3,.15,2.1),s=(.36,.13,.22),q=(math.cos(.37),0,math.sin(.37),0),
         a=.7,dc=(.1,-.15,.22),ds=(1.9,1.2,1.4),da=.55),
    dict(p=(.55,-.25,3.0),s=(.18,.32,.11),q=(math.cos(.23),math.sin(.23),0,0),
         a=.43,dc=(-.17,.23,.05),ds=(1.3,1.8,1.1),da=.6),
    dict(p=(.05,.2,3.5),s=(.28,.19,.3),q=(math.cos(.41),0,0,math.sin(.41)),
         a=.62,dc=(.04,.08,-.13),ds=(1.5,1.1,1.6),da=.35),
]
for i,g in enumerate(G):
    g["sh"]=[[.08*math.sin(1.7*(1+j)+2.3*c+.6*i) for j in range(15)] for c in range(3)]

def logit(x):
    return math.log(x/(1-x))

def prepare(root):
    root.mkdir()
    (root/"cameras.txt").write_text(f"1 PINHOLE {W} {H} {FX} {FY} {CX} {CY}\n")
    (root/"images.txt").write_text("1 1 0 0 0 "+" ".join(map(str,T))+" 1 synthetic.png\n\n")
    (root/"points3D.txt").write_text("1 0 0 2 0 0 0 0\n")
    fields=["x","y","z","f_dc_0","f_dc_1","f_dc_2","opacity"]+[f"scale_{j}" for j in range(3)]+[f"rot_{j}" for j in range(4)]+[f"f_rest_{j}" for j in range(45)]+["dog_opacity"]+[f"dog_scale_{j}" for j in range(3)]
    with (root/"scene.ply").open("w",encoding="ascii",newline="\n") as out:
        out.write("ply\nformat ascii 1.0\nelement vertex 3\n")
        out.write("".join(f"property double {name}\n" for name in fields)+"end_header\n")
        for g in G:
            vals=[*g["p"],*g["dc"],logit(g["a"]),*map(math.log,g["s"]),*g["q"],
                *(a for c in g["sh"] for a in c),logit(g["da"]),*map(math.log,g["ds"])]
            out.write(" ".join(format(a,".17g") for a in vals)+"\n")

def legendre(l,m,z):
    p=1.
    for j in range(1,m+1):
        p*=-(2*j-1)*math.sqrt(max(0.,1-z*z))
    if l==m:return p
    q=z*(2*m+1)*p
    for j in range(m+2,l+1):
        p,q=q,((2*j-1)*z*q-(j+m-1)*p)/(j-m)
    return q

def basis(direction,degree):
    x,y,z=direction
    norm=math.sqrt(x*x+y*y+z*z);z=z/norm;phi=math.atan2(y,x)
    result=[]
    for l in range(degree+1):
        for m in range(-l,l+1):
            k=abs(m)
            value=math.sqrt((2*l+1)/(4*math.pi)*math.factorial(l-k)/math.factorial(l+k))*legendre(l,k,z)
            if m<0:value*=math.sqrt(2)*math.sin(k*phi)
            if m>0:value*=math.sqrt(2)*math.cos(k*phi)
            result.append(value)
    return result

def rotation_axes(q):
    # Rotate each Euclidean basis vector by quaternion-vector multiplication.
    w,*u=q
    def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    axes=[]
    for j in range(3):
        v=tuple(float(i==j) for i in range(3))
        c=cross(u,v);d=cross(u,c)
        axes.append(tuple(v[i]+2*(w*c[i]+d[i]) for i in range(3)))
    return axes

def conic(g,p,scales):
    x,y,z=p
    # Covariance as sum of outer products of projected principal axes.
    A=.3;B=0.;D=.3
    for axis,s in zip(rotation_axes(g["q"]),scales):
        dx=s*FX*(axis[0]-x*axis[2]/z)/z
        dy=s*FY*(axis[1]-y*axis[2]/z)/z
        A+=dx*dx;B+=dx*dy;D+=dy*dy
    det=A*D-B*B
    return (D/det,-B/det,A/det)

def kernel(conic,dx,dy,a):
    c,b,d=conic
    q=c*dx*dx+2*b*dx*dy+d*dy*dy
    return min(.99,a*math.exp(-q/2)) if q<=CUTOFF*CUTOFF else 0.

def reference(degree,dog):
    start=time.perf_counter()
    splats=[]
    for g in G:
        p=tuple(x+t for x,t in zip(g["p"],T));x,y,z=p
        b=basis(p,degree)
        rgb=[]
        for c in range(3):
            values=[g["dc"][c],*g["sh"][c]][:len(b)]
            col=max(0.,.5+sum(a*v for a,v in zip(b,values)))
            rgb.append(min(1.,col) if degree==0 else col)
        splats.append((z,FX*x/z+CX,FY*y/z+CY,conic(g,p,g["s"]),
            conic(g,p,[a*b for a,b in zip(g["s"],g["ds"])]),g["a"],g["da"],rgb))
    splats.sort(key=lambda z:z[0])
    result={};negative=0
    for v in range(H):
        for u in range(W):
            trans=1.;out=[0.,0.,0.]
            for z,cx,cy,c,cd,a,da,rgb in splats:
                weight=kernel(c,u-cx,v-cy,a)
                if dog:weight-=kernel(cd,u-cx,v-cy,a*da)
                negative+=weight<0
                for ch in range(3):out[ch]+=trans*weight*rgb[ch]
                trans*=1-weight
            result[(u,v)]=[max(0.,min(1.,out[ch]+trans*BG[ch])) for ch in range(3)]
    return result,negative,time.perf_counter()-start

def verify(root):
    summaries=[]
    for degree,dog in [(0,False),(1,False),(3,False),(3,True)]:
        label=f"sh{degree}_dog{int(dog)}"
        ref,negative,elapsed=reference(degree,dog)
        errors=[]
        with (root/(label+".csv")).open(newline="") as stream:
            rows=list(csv.DictReader(stream))
        assert len(rows)==W*H
        seen=set()
        for row in rows:
            key=(int(row["u"]),int(row["v"]))
            assert key not in seen;seen.add(key)
            for ch,truth in zip(("red","green","blue"),ref[key]):
                err=abs(float(row[ch])-truth)
                if err>1/255+1e-8:raise AssertionError((label,key,ch,float(row[ch]),truth,err))
                errors.append(err)
        assert seen==set(ref)
        if dog:assert negative>0
        summaries.append(dict(case=label,channels=len(errors),max_abs_error=max(errors),
            rmse=math.sqrt(sum(x*x for x in errors)/len(errors)),
            negative_kernel_samples=negative,python_reference_seconds=elapsed))
    (root/"gaussian_oracle.json").write_text(json.dumps(dict(cases=summaries,
        cuda_parity=False,physical_validation=False),indent=2)+"\n")
    print("AQT_GAUSSIAN_INDEPENDENT_FULL_IMAGE_PASS",sum(s["channels"] for s in summaries),"RGB values")

if __name__=="__main__":
    if len(sys.argv)!=3 or sys.argv[1] not in ("prepare","verify"):
        raise SystemExit("usage: habitat_gaussian_oracle.py prepare|verify OUTPUT_DIR")
    (prepare if sys.argv[1]=="prepare" else verify)(pathlib.Path(sys.argv[2]))
