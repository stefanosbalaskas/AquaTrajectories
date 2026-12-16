import io,pathlib,struct,tempfile,unittest,zlib
from selective_bag_intake import extract_deflate
class MemberTests(unittest.TestCase):
    def fixture(self,corrupt=False):
        data=b"ROS-like test bytes"*100000
        enc=zlib.compressobj(6,zlib.DEFLATED,-15)
        comp=enc.compress(data)+enc.flush()
        crc=zlib.crc32(data)&0xffffffff
        if corrupt:crc^=1
        desc=struct.pack("<IIQQ",0x08074b50,crc,len(comp),len(data))
        return data,io.BytesIO(comp+desc+b"next header filler")
    def test_exact_member(self):
        data,stream=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"bag"
            result=extract_deflate(stream,p,len(data))
            self.assertEqual(p.read_bytes(),data)
            self.assertEqual(result["uncompressed_bytes"],len(data))
    def test_corrupt_descriptor(self):
        data,stream=self.fixture(True)
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"descriptor"):extract_deflate(stream,pathlib.Path(d)/"bag",len(data))
    def test_output_budget(self):
        data,stream=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"cap"):extract_deflate(stream,pathlib.Path(d)/"bag",len(data),max_output=1)
    def test_size_mismatch(self):
        data,stream=self.fixture()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,"expected size"):extract_deflate(stream,pathlib.Path(d)/"bag",len(data)-1)
if __name__=="__main__":unittest.main(verbosity=2)
