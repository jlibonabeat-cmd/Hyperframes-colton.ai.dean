import json, subprocess, numpy as np, sys
sys.path.insert(0,"."); from cook_clock_ocr import ocr
from concurrent.futures import ProcessPoolExecutor
FPS=10; f=sys.argv[1]
raw=subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"fps={FPS},crop=150:46:900:3","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,46,150,3)
with ProcessPoolExecutor(2) as ex: res=list(ex.map(ocr,list(fr),chunksize=20))
C=json.load(open("clock.json")); C[f]=[(i/FPS,r) for i,r in enumerate(res)]; json.dump(C,open("clock.json","w"))
