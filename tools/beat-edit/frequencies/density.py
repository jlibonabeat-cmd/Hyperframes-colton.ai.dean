import json, subprocess, numpy as np
BAR=4*60/173; STEP=BAR/16
runs=json.load(open("runs.json")); ph=json.load(open("ph.json"))
PH={"02_serum_chord":974,"03_serum2":974,"08_unl":524}
def notes(f):
    f=f.astype(np.int16); B,G,R=f[...,0],f[...,1],f[...,2]
    return (G>170)&(G-R>50)&(B>100)&(B<230)
for name in ["02_serum_chord","03_serum2","06_leadin","08_unl"]:
    r=max(runs[f"rec/{name}.mp4"],key=lambda x:x["t1"]-x["t0"])
    print(name, f"bars {r['s0']/16+1:.2f}-{r['s1']/16+1:.2f}")
    ys=[]
    for bar in range(21,37):
        row=[]
        for beat in range(4):
            s=(bar-1)*16+beat*4+2      # mid-beat
            t=(s-r["b"])/r["rate"]
            if not (r["t0"]<=t<=r["t1"]): row.append("  -  "); continue
            b=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f"rec/{name}.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"])
            f=np.frombuffer(b,np.uint8).reshape(1200,1920,3)
            m=notes(f[180:890]); 
            x=PH.get(name) or ph[name][min(int(t*30),len(ph[name])-1)] or 0
            near=m[:,max(0,x-460):x-460+40].sum() if False else m[:, max(0,x-20):x+20].sum()
            vis=m[:, max(0,x-60):x+400].sum()
            yy=np.nonzero(m[:,max(0,x-60):x+400].any(1))[0]+180
            if len(yy): ys+=list(yy)
            row.append(f"{near:4d}/{vis//100:3d}")
        print(f"  bar{bar}", " ".join(row))
    if ys: print("  note y pct 5/50/95:", np.percentile(ys,[5,50,95]).astype(int))
