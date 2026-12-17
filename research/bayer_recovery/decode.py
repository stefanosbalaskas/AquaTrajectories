"""Paired colour decoding, strict PNG Bayer8 metadata; no image redistribution."""
import cv2
import numpy as np
# Explicit four-letter aliases avoid the ambiguity of OpenCV's historical
# two-letter names. Output BGR for Ultralytics numpy input.
CODES={p:getattr(cv2,"COLOR_Bayer"+p.upper()+"2BGR") for p in ("rggb","bggr","gbrg","grbg")}
def decode(payload,fmt):
    formats={f"bayer_{p}8; png compressed bayer_{p}8":p for p in CODES}
    pattern=formats.get(fmt.strip().lower())
    if pattern is None:raise ValueError("unsupported or inconsistent compressed Bayer format: "+fmt)
    if not payload.startswith(b"\x89PNG\r\n\x1a\n"):raise ValueError("not PNG")
    raw=cv2.imdecode(np.frombuffer(payload,np.uint8),cv2.IMREAD_UNCHANGED)
    if raw is None or raw.ndim!=2 or raw.dtype!=np.uint8:raise ValueError("expected single-channel 8-bit mosaic")
    original=cv2.imdecode(np.frombuffer(payload,np.uint8),cv2.IMREAD_COLOR)
    corrected=cv2.cvtColor(raw,CODES[pattern])
    if not np.array_equal(original,cv2.cvtColor(raw,cv2.COLOR_GRAY2BGR)):raise ValueError("baseline decode is not replicated mosaic")
    return raw,original,corrected
def selftest():
    bgr=(31,113,219)
    for pattern in CODES:
        raw=np.empty((32,40),np.uint8)
        for k,ch in enumerate(pattern):raw[k//2::2,k%2::2]=bgr["bgr".index(ch)]
        ok,p=cv2.imencode(".png",raw);assert ok
        fmt=f"bayer_{pattern}8; png compressed bayer_{pattern}8"
        a,b,c=decode(p.tobytes(),fmt)
        assert np.array_equal(a,raw)
        assert np.all(c[2:-2,2:-2]==np.array(bgr)),(pattern,c[10,10])
        assert np.all(b[:,:,0]==b[:,:,2])
        for bad in (fmt.replace("8;","16;"),"mono8; png compressed mono8",fmt.replace("png","jpeg"),fmt.replace(f"compressed bayer_{pattern}",f"compressed bayer_{next(p for p in CODES if p!=pattern)}")):
            try:decode(p.tobytes(),bad)
            except ValueError:pass
            else:raise AssertionError("invalid format accepted")
    print("AQT_BAYER_KNOWN_ANSWER_PASS 4 patterns, 16 rejection cases")
if __name__=="__main__":selftest()
