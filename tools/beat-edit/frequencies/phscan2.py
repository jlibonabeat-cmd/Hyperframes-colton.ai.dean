import subprocess, numpy as np, json
from concurrent.futures import ProcessPoolExecutor
SPEC={"01_macro":((87,192,139),40),"04_sax":((121,119,56),40),"05_fill":((123,120,62),40),"07_drums":((119,116,67),40)}
def scan(name):
    c,tol=SPEC[name]
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",f"rec/{name}.mp4","-vf","fps=30,crop=1400:900:500:220","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    out=[]
    while True:
        b=pr.stdout.read(900*1400*3)
        if len(b)<900*1400*3: break
        f=np.frombuffer(b,np.uint8).reshape(900,1400,3)
        m=(np.abs(f.astype(np.int16)-np.array(c)).sum(2)<tol).sum(0)
        x=int(np.argmax(m)); out.append(x+500 if m[x]>250 else None)
    return name,out
res=json.load(open("ph.json"))
with ProcessPoolExecutor(2) as ex:
    for n,o in ex.map(scan,list(SPEC)):
        res[n]=o; print(n,len(o),sum(1 for x in o if x), [o[i] for i in range(0,len(o),30)])
json.dump(res,open("ph.json","w"))
