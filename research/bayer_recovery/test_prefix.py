"""Synthetic tests of prefix payload decoding and one-to-one pairing."""
import struct
import unittest
from prefix_frames import pairs,parse_message
def pack(n):return struct.pack("<I",n)
def st(x):return pack(len(x))+x
def fs(d):return b"".join(st(k+b"="+v) for k,v in d.items())
def rec(h,d):return st(fs(h))+st(d)
def connection(k,side):
    return rec({b"op":b"\x07",b"conn":pack(k),b"topic":f"/stereo_ch3/{side}/image_raw/compressed".encode()},fs({b"type":b"sensor_msgs/CompressedImage"}))
def message(k,i,offset=0):
    side="left" if k==1 else "right"
    pattern="gbrg" if k==1 else "rggb"
    payload=f"test-{side}-{i}".encode()
    m=pack(i)+pack(1)+pack(i*100_000_000+offset)+st(f"camera_{side}".encode())+st(f"bayer_{pattern}8; png compressed bayer_{pattern}8".encode())+st(payload)
    return rec({b"op":b"\x02",b"conn":pack(k)},m),m
def bag(n=7,skew=500_000):
    body=connection(1,"left")+connection(2,"right")
    for i in range(n):
        body+=message(1,i)[0]+message(2,i,skew)[0]
    return b"#ROSBAG V2.0\n"+rec({b"op":b"\x05",b"compression":b"none",b"size":pack(len(body))},body)
class PrefixTests(unittest.TestCase):
    def test_six_pairs(self):
        selected,counts=pairs(bag())
        self.assertEqual(counts,{"left_messages":7,"right_messages":7})
        self.assertEqual(len(selected),6)
        for k,(i,j,dt,l,r) in enumerate(selected):
            self.assertEqual((i,j,dt),(k,k,.5))
            self.assertEqual(l["payload"],f"test-left-{k}".encode())
            self.assertEqual(r["payload"],f"test-right-{k}".encode())
    def test_reject_excess_skew(self):
        with self.assertRaises(ValueError):pairs(bag(skew=21_000_000))
    def test_reject_incomplete(self):
        for x in (bag(n=6),bag()[:-1]):
            with self.assertRaises(ValueError):pairs(x)
    def test_payload_length(self):
        m=message(1,0)[1]
        for x in (m[:-1],m+b"x"):
            with self.assertRaises(ValueError):parse_message(x)
if __name__=="__main__":unittest.main()
