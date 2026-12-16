import io,struct,unittest,zipfile
from nested_prefix import inspect_prefix,local_header
class PrefixTests(unittest.TestCase):
    def test_deflated_nested_zip(self):
        inner=io.BytesIO()
        with zipfile.ZipFile(inner,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("dir/","");z.writestr("dir/record.bag",b"abcdef"*100)
        outer=io.BytesIO()
        with zipfile.ZipFile(outer,"w",compression=zipfile.ZIP_DEFLATED) as z:z.writestr("nested.zip",inner.getvalue())
        with zipfile.ZipFile(outer) as z:
            with z.open("nested.zip") as stream:h=inspect_prefix(stream)
        self.assertEqual(h[-1]["name"],"dir/record.bag")
        self.assertEqual(h[-1]["uncompressed_bytes"],600)
        self.assertFalse(h[-1]["data_descriptor"])
    def test_zip64(self):
        name=b"record.bag";size=2**32+7;compressed=2**32+3
        extra=struct.pack("<HHQQ",1,16,size,compressed)
        h=struct.pack("<I5H3I2H",0x04034b50,45,0,8,0,0,0,0xffffffff,0xffffffff,len(name),len(extra))+name+extra
        row=local_header(io.BytesIO(h))
        self.assertEqual(row["uncompressed_bytes"],size)
        self.assertEqual(row["compressed_bytes"],compressed)
    def test_unsafe(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:z.writestr("../bad.bag","bad")
        buf.seek(0)
        with self.assertRaisesRegex(ValueError,"unsafe"):inspect_prefix(buf)
    def test_descriptor_not_guessed(self):
        name=b"file.bag"
        h=struct.pack("<I5H3I2H",0x04034b50,20,8,8,0,0,0,0,0,len(name),0)+name
        self.assertTrue(inspect_prefix(io.BytesIO(h))[-1]["data_descriptor"])
if __name__=="__main__":unittest.main(verbosity=2)
