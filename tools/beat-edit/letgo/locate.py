import numpy as np, subprocess, json, glob
SR=4000; BAR=4*60/146
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32).copy()
m=load("beat.mp3"); N=1<<int(np.ceil(np.log2(len(m)+SR*4))); M=np.fft.rfft(m,N); cs=np.concatenate([[0],np.cumsum(m**2)])
W=2*SR; out={}
for f in sorted(glob.glob("rec/*.mp4")):
    r=load(f); rows=[]
    for i in range(0,len(r)-W,SR//2):
        w=r[i:i+W]; e=np.sqrt((w**2).sum())
        if e<1e-2: rows.append((i/SR,0,None)); continue
        c=np.fft.irfft(M*np.conj(np.fft.rfft(w,N)),N)[:len(m)-W]
        se=np.sqrt(np.maximum(cs[W:len(m)]-cs[:len(m)-W],1e-9))[:len(c)]; se=np.maximum(se,0.3*np.median(se))
        nc=c/(se*e); k=int(np.argmax(nc)); rows.append((i/SR,float(nc[k]),k/SR))
    out[f]=rows
    # summarize runs with constant D = song - clip
    runs=[];cur=None
    for t,rr,k in rows:
        if rr<0.6 or k is None: continue
        D=round(k-t,2)
        if cur and abs(D-cur[2])<0.04 and t-cur[1]<=1.0: cur[1]=t; cur[3].append(rr); cur[4].append(k-t)
        else:
            if cur: runs.append(cur)
            cur=[t,t,D,[rr],[k-t]]
    if cur: runs.append(cur)
    print(f)
    for a,b,D,rs,Ds in runs:
        if b-a>=1: print(f"   clip {a:5.1f}-{b+2:5.1f}  song {a+np.median(Ds):6.2f}-{b+2+np.median(Ds):6.2f} (bars {(a+np.median(Ds))/BAR+1:5.2f}-{(b+2+np.median(Ds))/BAR+1:5.2f})  D {np.median(Ds):.3f}  r {np.median(rs):.2f}")
json.dump(out,open("locate.json","w"))
