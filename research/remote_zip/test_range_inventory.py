"""Local deterministic HTTP range server and genuine ZIP fixture tests."""
import io
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from range_inventory import RemoteZip,inventory

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        blob=self.server.blob
        if self.server.ignore:
            self.send_response(200);self.end_headers();return
        a,b=map(int,self.headers["Range"][6:].split("-"))
        self.send_response(206)
        self.send_header("Content-Range",f"bytes {a}-{b}/{len(blob)}")
        if not self.server.no_validator:self.send_header("ETag",'"changed"' if self.server.changed else '"fixture-v1"')
        self.send_header("Content-Length",str(b-a+1));self.end_headers()
        self.wfile.write(blob[a:b+1])

class RangeTest(unittest.TestCase):
    def setUp(self):
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_STORED) as z:
            z.writestr("a/video.bag",b"x"*1024*1024)
            z.writestr("b/calibration.yaml","test")
        self.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        self.server.blob=buf.getvalue();self.server.ignore=False;self.server.changed=False;self.server.no_validator=False
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.url=f"http://127.0.0.1:{self.server.server_port}/fixture.zip"
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
    def test_inventory(self):
        out=inventory(self.url)
        self.assertEqual(out["members"],2)
        self.assertEqual(out["bag_members"][0]["uncompressed_bytes"],1024*1024)
        self.assertLess(out["range_transfer_bytes"],out["archive_bytes"])
        self.assertFalse(out["whole_archive_checksum_verified"])
    def test_ignored_range(self):
        self.server.ignore=True
        with self.assertRaisesRegex(ValueError,"honor"):RemoteZip(self.url)
    def test_changed_object(self):
        with RemoteZip(self.url) as x:
            self.server.changed=True
            with self.assertRaisesRegex(ValueError,"validator"):x.read(1)
    def test_missing_validator_is_inventory_only(self):
        self.server.no_validator=True
        with self.assertRaisesRegex(ValueError,"stable remote"):RemoteZip(self.url)
        a=inventory(self.url,inventory_without_validator=True)
        b=inventory(self.url,inventory_without_validator=True)
        self.assertEqual(a["validator"],("absent",None))
        self.assertEqual(a["directory_fingerprint_sha256"],b["directory_fingerprint_sha256"])
        self.assertFalse(a["member_contents_read"])
    def test_budget(self):
        with self.assertRaisesRegex(ValueError,"budget"):
            with RemoteZip(self.url,max_transfer=32) as x:x.read(1)
if __name__=="__main__":unittest.main(verbosity=2)
