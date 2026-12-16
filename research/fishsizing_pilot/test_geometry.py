import unittest
import numpy as np
from geometry import correspondences,extent
class Geometry(unittest.TestCase):
    def test_exact_rectified_plane(self):
        P1=np.array([[100.,0,40,0],[0,100,30,0],[0,0,1,0]])
        P2=P1.copy();P2[0,3]=-10
        dl=np.full((60,80),10.);dr=np.full((60,80),-10.)
        ml=np.zeros((60,80),bool);ml[25:35,25:65]=True
        mr=np.zeros_like(ml);mr[25:35,15:55]=True
        p,m=correspondences(dl,dr,ml,mr,P1,P2)
        self.assertEqual(len(p),400)
        np.testing.assert_allclose(p[:,2],1)
        np.testing.assert_allclose(p[:,0],(m[:,0]-40)/100)
        dr[:]=-2
        self.assertEqual(len(correspondences(dl,dr,ml,mr,P1,P2)[0]),0)
    def test_longitudinal_extent(self):
        x=np.linspace(-.15,.15,1000)
        p=np.column_stack((x,.001*np.sin(np.arange(1000)),1+.001*np.cos(np.arange(1000))))
        r=extent(p)
        self.assertAlmostEqual(r["extent_cm"],29.4,places=3)
    def test_reject_insufficient(self):
        with self.assertRaisesRegex(ValueError,"insufficient"):extent(np.zeros((10,3)))
if __name__=="__main__":unittest.main(verbosity=2)
