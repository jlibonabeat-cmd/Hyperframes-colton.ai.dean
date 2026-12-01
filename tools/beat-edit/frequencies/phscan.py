import subprocess, numpy as np, json, sys
from concurrent.futures import ProcessPoolExecutor
def scan(name):
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"rec/{name}.mp4","-vf","fps=30,crop=1450:520:460:180","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    fr=np.frombuffer(raw,np.uint8).reshape(-1,520,1450,3)
    out=[]
    for f in fr:
        f=f.astype(np.int16); B,G,R=f[...,0],f[...,1],f[...,2]
        m=(R<18)&(G>36)&(np.abs(B-G)<16)
        col=m.sum(0)
        x=int(np.argmax(col)); out.append(x+460 if col[x]>120 else None)
    return name,out
names=sys.argv[1:]
res={}
with ProcessPoolExecutor(2) as ex:
    for n,o in ex.map(scan,names):
        res[n]=o; v=[x for x in o if x]; print(n,len(o),"found",len(v))
json.dump(res,open("ph.json","w"))
