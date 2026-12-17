"""Independent bounded visual-hull regression and geometric mesh checks."""
import importlib.util
import pathlib
import tempfile
import unittest
import json
import numpy as np

P=pathlib.Path(__file__).resolve().parents[1]/"inst/python/habitat_visual_hull.py"
spec=importlib.util.spec_from_file_location("hull",P)
hull=importlib.util.module_from_spec(spec);spec.loader.exec_module(hull)

class HullTests(unittest.TestCase):
    def views(self):
        K=np.array([[8,0,8],[0,8,8],[0,0,1]],float)
        a=np.zeros((17,17),bool);a[6:11,6:11]=True
        b=np.zeros((17,17),bool);b[6:11,2:7]=True
        return [(K,np.eye(3),np.zeros(3),a),(K,np.eye(3),np.array([-2,0,0]),b)]

    def test_independent_scalar_oracle(self):
        v=self.views()
        lo=(-2,-2,2);hi=(2,2,6);s=.25
        actual=hull.visual_hull(v,lo,hi,s,chunk=17)
        truth=np.zeros((16,16,16),bool)
        for i,j,k in np.ndindex(truth.shape):
            x,y,z=np.array(lo)+s*(np.array([i,j,k])+.5)
            uv=[(8*x/z+8,8*y/z+8),(8*(x-2)/z+8,8*y/z+8)]
            truth[i,j,k]=all(0<=int(np.floor(u+.5))<17 and 0<=int(np.floor(w+.5))<17
                and v[a][3][int(np.floor(w+.5)),int(np.floor(u+.5))]
                for a,(u,w) in enumerate(uv))
        np.testing.assert_array_equal(actual,truth)
        self.assertGreater(actual.sum(),0)
        self.assertLess(actual.sum(),actual.size)
        np.testing.assert_array_equal(hull.visual_hull(v,lo,hi,s,chunk=1024),truth)

    def test_mesh_known_volume_area_winding(self):
        occ=np.ones((2,3,4),bool);s=.5
        v,f=hull.boundary_mesh(occ,(0,0,0),s)
        a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]
        volume=np.einsum("ij,ij->i",a,np.cross(b,c)).sum()/6
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1).sum()/2
        self.assertAlmostEqual(volume,3)
        self.assertAlmostEqual(area,13)
        self.assertEqual(len(f),104)
        with self.assertRaisesRegex(ValueError,"budget"):
            hull.boundary_mesh(occ,(0,0,0),s,max_faces=1)

    def test_invalid_and_empty(self):
        v=self.views()
        with self.assertRaisesRegex(ValueError,"duplicate"):
            hull.visual_hull([v[0],v[0]],(0,0,2),(1,1,3),.25)
        with self.assertRaisesRegex(ValueError,"budget"):
            hull.visual_hull(v,(0,0,2),(1,1,3),.25,max_voxels=5)
        with self.assertRaisesRegex(ValueError,"integer"):
            hull.visual_hull(v,(0,0,2),(1,1,3),.3)
        v[0][3][:]=False
        actual=hull.visual_hull(v,(0,0,2),(1,1,3),.25)
        self.assertFalse(actual.any())
        a,b=hull.boundary_mesh(actual,(0,0,2),.25)
        self.assertEqual(a.shape,(0,3));self.assertEqual(b.shape,(0,3))

    def test_file_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            d=pathlib.Path(d);views=[]
            for i,(K,R,t,m) in enumerate(self.views()):
                p=d/f"mask{i}.npy";np.save(p,m)
                views.append(dict(camera_id=f"c{i}",K=K.tolist(),R_w2c=R.tolist(),
                    t_w2c=t.tolist(),mask_npy=p.name,aligned_time_s=0))
            cfg=dict(units="m",coordinate_frame="tank",fish_id="001",frame_id="f0",
                projection_model="undistorted_pinhole",max_skew_s=.01,
                lower=[-2,-2,2],upper=[2,2,6],voxel=.25,views=views)
            p=d/"config.json";p.write_text(json.dumps(cfg))
            out=d/"result";m=hull.run(p,out)
            self.assertFalse(m["physical_validation"])
            self.assertGreater(m["occupied_voxels"],0)
            for name,digest in m["output_sha256"].items():
                self.assertEqual(hull.sha(out/name),digest)
            with self.assertRaises(FileExistsError):hull.run(p,out)
            cfg["views"][1]["aligned_time_s"]=.1;p.write_text(json.dumps(cfg))
            with self.assertRaisesRegex(ValueError,"timestamps"):hull.run(p,d/"bad")
            self.assertFalse((d/"bad").exists())

if __name__=="__main__":
    unittest.main(verbosity=2)
