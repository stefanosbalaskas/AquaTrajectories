"""Independent rectified DLT arithmetic benchmark, not stereo matching or physical accuracy."""
import argparse,json,pathlib,time
import numpy as np
import torch

def fixture():
    rng=np.random.default_rng(20261217)
    f,b,cx,cy=640.,.12,512.,384.
    P=np.array([[[f,0,cx,0],[0,f,cy,0],[0,0,1,0]],[[f,0,cx,-f*b],[0,f,cy,0],[0,0,1,0]]],float)
    xyz=np.column_stack((rng.uniform(-.15,.15,1000),rng.uniform(-.1,.1,1000),rng.uniform(.3,3.2,1000)))
    h=np.column_stack((xyz,np.ones(len(xyz))))
    uv=np.stack([(h@p.T)[:,:2]/(h@p.T)[:,2:] for p in P],axis=1)
    # Equal vertical coordinates preserve rectification. Add disparity error only.
    noisy=uv.copy();noisy[:,1,0]+=rng.normal(0,.15,len(xyz))
    invalid=np.array([[[512,384],[512,384]],[[512,384],[513,384]],[[np.nan,384],[500,384]],[[512,384],[511,385]]])
    return P,xyz,uv,np.concatenate((noisy,invalid))
def eligible(uv):
    return np.isfinite(uv).all((1,2))&((uv[:,0,0]-uv[:,1,0])>1e-6)&(np.abs(uv[:,0,1]-uv[:,1,1])<=1e-9)
def oracle(P,uv):
    valid=eligible(uv);result=np.full((len(uv),3),np.nan)
    f=P[0,0,0];cx=P[0,0,2];cy=P[0,1,2];b=-P[1,0,3]/f
    q=uv[valid];z=f*b/(q[:,0,0]-q[:,1,0])
    result[valid]=np.column_stack(((q[:,0,0]-cx)*z/f,(q[:,0,1]-cy)*z/f,z))
    return valid,result
def dlt(P,uv,device):
    p=torch.as_tensor(P,device=device,dtype=torch.float64)
    x=torch.as_tensor(uv,device=device,dtype=torch.float64)
    valid=torch.isfinite(x).all(dim=2).all(dim=1)&((x[:,0,0]-x[:,1,0])>1e-6)&((x[:,0,1]-x[:,1,1]).abs()<=1e-9)
    q=x[valid]
    A=torch.stack((q[:,0,0,None]*p[0,2]-p[0,0],q[:,0,1,None]*p[0,2]-p[0,1],q[:,1,0,None]*p[1,2]-p[1,0],q[:,1,1,None]*p[1,2]-p[1,1]),dim=1)
    _,_,Vh=torch.linalg.svd(A,full_matrices=False)
    h=Vh[:,-1,:]
    if not torch.all(h[:,3].abs()>1e-12):raise RuntimeError("homogeneous normalization failed")
    out=torch.full((len(x),3),float("nan"),dtype=torch.float64,device=device)
    out[valid]=h[:,:3]/h[:,3,None]
    return valid.cpu().numpy(),out.cpu().numpy()
def measure(device,P,xyz,uv,noisy):
    runs=[];last=None
    for _ in range(3):
        t=time.perf_counter();v,a=dlt(P,uv,device);w,b=dlt(P,noisy,device)
        if device=="cuda":torch.cuda.synchronize()
        runs.append(time.perf_counter()-t)
        if last is not None:
            assert np.array_equal(v,last[0]) and np.array_equal(w,last[2])
            assert np.allclose(a,last[1],rtol=0,atol=1e-8,equal_nan=True) and np.allclose(b,last[3],rtol=0,atol=1e-8,equal_nan=True)
        last=(v,a,w,b)
    vo,ao=oracle(P,uv);wo,bo=oracle(P,noisy)
    assert np.array_equal(v,vo) and np.array_equal(w,wo)
    assert v.sum()==1000 and w.sum()==1000 and not w[-4:].any()
    assert np.isnan(b[~w]).all()
    e=float(np.max(np.abs(a-xyz)));e2=float(np.nanmax(np.abs(b-bo)));e3=float(np.max(np.abs(a-ao)))
    assert max(e,e2,e3)<1e-8
    return {"device":device,"known_truth_max_error_m":e,"noisy_rectified_oracle_max_error_m":e2,"exact_rectified_oracle_max_error_m":e3,"coordinate_comparisons":6000,"invalid_rows_rejected":4,"repetitions":3,"wall_seconds_including_transfer":runs},last
def main(out,require_cuda):
    P,xyz,uv,noisy=fixture()
    if require_cuda and not torch.cuda.is_available():raise RuntimeError("CUDA required but unavailable; no fallback allowed")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    cpu,c=measure("cpu",P,xyz,uv,noisy)
    result={"benchmark":"rectified float64 DLT arithmetic only","torch_version":torch.__version__,"numpy_version":np.__version__,
      "cpu":cpu,"cuda_available":torch.cuda.is_available(),"cuda":None,"cpu_cuda_max_difference_m":None,"physical_accuracy_verified":False}
    if torch.cuda.is_available():
        gpu,g=measure("cuda",P,xyz,uv,noisy)
        assert np.array_equal(c[0],g[0]) and np.array_equal(c[2],g[2])
        err=max(float(np.nanmax(np.abs(c[1]-g[1]))),float(np.nanmax(np.abs(c[3]-g[3]))))
        assert err<1e-8
        result.update(cuda=gpu,cpu_cuda_max_difference_m=err,cuda_device=torch.cuda.get_device_name(0),cuda_version=torch.version.cuda)
    else:result["cuda_status"]="not_executed_no_cuda"
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print("AQT_DLT_DEVICE_PARITY",json.dumps(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("out",type=pathlib.Path);p.add_argument("--require-cuda",action="store_true");a=p.parse_args()
    main(a.out,a.require_cuda)
