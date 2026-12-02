import json, subprocess, numpy as np
BAR=4*60/146; STEP=BAR/16
runs=json.load(open("runs.json"))
def ph(f):
    g=f[150:860,300:1900].astype(np.int16); B,G,R=g[...,0],g[...,1],g[...,2]
    m=(R<12)&(G+B>50)
    col=m.sum(0); x=int(np.argmax(col)); return x+300 if col[x]>200 else None
def notes(f): g=f.astype(np.int16); return (g[...,1]>170)&(g[...,1]-g[...,2]>50)&(g[...,0]>100)&(g[...,0]<230)
for name,i in (("02_pigments",0),("03_pluck",0),("04_pluckin",0),("05_bass",0),("05_bass",1)):
    rs=sorted(runs[f"rec/{name}.mp4"],key=lambda r:r["t0"]); r=[x for x in rs if x["t1"]-x["t0"]>5][i]
    print(name,i,f"clip {r['t0']:.1f}-{r['t1']:.1f}")
    for bar in range(9,17):
        row=[]
        for beat in range(4):
            s=(bar-1)*16+beat*4+2; t=(s-r["b"])/r["rate"]
            if not (r["t0"]<=t<=r["t1"]): row.append("   -    "); continue
            b=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f"rec/{name}.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"])
            f=np.frombuffer(b,np.uint8).reshape(1200,1920,3); x=ph(f); m=notes(f[150:880])
            near=m[:,max(0,(x or 0)-25):(x or 0)+25].sum() if x else -1
            vis=m[:,(x or 300):].sum()
            row.append(f"{x or 0:4d}:{near:4d}/{vis//100:3d}")
        print(f"  bar{bar}", " ".join(row))
