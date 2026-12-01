import json, subprocess, numpy as np, glob, sys
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,"."); from cook_clock_ocr import ocr
FPS=10
def do(f):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"fps={FPS},crop=150:46:890:3","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,46,150,3)
    return f,[(i/FPS,ocr(fr[i])) for i in range(len(fr))]
out={}
with ProcessPoolExecutor(2) as ex:
    for f,rows in ex.map(do,sorted(glob.glob("rec/*.mp4"))):
        out[f]=rows; print(f,len(rows),sum(1 for r in rows if r[1]),flush=True)
json.dump(out,open("clock.json","w"))
