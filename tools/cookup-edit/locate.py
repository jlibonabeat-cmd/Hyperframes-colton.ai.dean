import numpy as np, subprocess, json
SR=4000
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",p,"-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32).copy()
rec=load("cookup.mp4"); smp=load("sample.mp3")
print(len(rec)/SR, len(smp)/SR)
W=3*SR; HOP=SR
N=1<<int(np.ceil(np.log2(len(smp)+W)))
S=np.fft.rfft(smp,N)
# running energy of sample for normalisation
cs=np.concatenate([[0],np.cumsum(smp**2)])
out=[]
for i in range(0,len(rec)-W,HOP):
    w=rec[i:i+W]; e=np.sqrt((w**2).sum())
    if e<1e-3*np.sqrt(W): out.append((i/SR,0.0,-1,float(e))); continue
    c=np.fft.irfft(S*np.conj(np.fft.rfft(w,N)),N)[:len(smp)-W]
    se=np.sqrt(cs[W:len(smp)]-cs[:len(smp)-W])[:len(c)]+1e-9
    se=np.maximum(se,0.3*np.median(se)); nc=c/(se*e); k=int(np.argmax(nc))
    out.append((i/SR,float(nc[k]),k/SR,float(e)))
json.dump(out,open("locate.json","w"))
