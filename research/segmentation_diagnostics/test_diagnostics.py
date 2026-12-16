import unittest
from types import SimpleNamespace
import numpy as np
from diagnose import inspect_result, summarize, SETTINGS, SAMPLES
class Fake:
    def __init__(self,x): self.x=np.array(x)
    def cpu(self): return self
    def numpy(self): return self.x
    def __getitem__(self,k): return Fake(self.x[k])
    def __len__(self): return len(self.x)
    def __float__(self): return float(self.x)
    def __int__(self): return int(self.x)
class DiagnosticTests(unittest.TestCase):
    def make(self,masks,boxes=None):
        n=len(masks) if masks is not None else (boxes or 0)
        b=SimpleNamespace(xyxy=Fake([[10,10,40,40]]*n),conf=Fake([.8]*n),cls=Fake([0]*n))
        class Boxes:
            def __len__(self): return n
        box=Boxes();box.xyxy=b.xyxy;box.conf=b.conf;box.cls=b.cls
        return SimpleNamespace(boxes=box,masks=None if masks is None else SimpleNamespace(data=Fake(masks)))
    def test_categories(self):
        m=np.zeros((64,64),bool);m[10:40,10:40]=True
        border=np.zeros_like(m);border[:30,:30]=True
        for masks,cat in [(None,"no_mask"),([m],"single_eligible"),([border],"single_ineligible"),([m,m],"multiple_masks")]:
            self.assertEqual(inspect_result(self.make(masks),(64,64,3))["category"],cat)
        self.assertEqual(inspect_result(self.make(None,2),(64,64,3))["box_count"],2)
    def test_grid(self):
        rows=[dict(setting=s[0],ordinal=i,camera=c,category="single_eligible" if c=="left" else "no_mask") for s in SETTINGS for i in SAMPLES for c in ("left","right")]
        for s in summarize(rows):
            self.assertEqual((s["images"],s["left_eligible_frames"],s["both_eligible_pairs"]),(12,6,0))
        with self.assertRaises(ValueError):summarize(rows[:-1])
        with self.assertRaises(ValueError):summarize(rows[:-1]+[rows[0]])
if __name__=="__main__":unittest.main()
