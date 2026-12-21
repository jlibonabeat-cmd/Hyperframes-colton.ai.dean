import json,numpy as np,subprocess
SR=11025;RATE=146/60*4;HOPN=256;HOP=HOPN/SR
def load(f,ss=0,t=None):
    a=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(t)] if t else [])+["-i",f,"-ac","1","-ar",str(SR),"-f","f32le","-"]
    return np.frombuffer(subprocess.check_output(a),np.float32)
def spec(x):
    n=2048;fr=np.lib.stride_tricks.sliding_window_view(x,n)[::HOPN]*np.hanning(n)
    S=np.abs(np.fft.rfft(fr,axis=1));f=np.fft.rfftfreq(n,1/SR)
    edges=np.geomspace(40,5000,49);M=np.stack([S[:,(f>=edges[i])&(f<edges[i+1])].sum(1) for i in range(48)],1)
    M=np.log1p(M*20);M-=M.mean(1,keepdims=True);M/=np.linalg.norm(M,axis=1,keepdims=True)+1e-9;return M
B=spec(load("beat.mp3"))
runs=json.load(open("runs.json"))
for f,rs in runs.items():
    for r in rs:
        if r["t1"]-r["t0"]<3: continue
        e=spec(load(f,r["t0"]+0.2,min(6,r["t1"]-r["t0"]-0.4)))
        L=len(e);K=len(B)-L
        sim=np.array([(B[k:k+L]*e).sum()/L for k in range(0,K,2)])
        pred=(r["b"]+RATE*(r["t0"]+0.2))/RATE;kp=int(pred/HOP)//2
        top=[];
        for k in np.argsort(sim)[::-1]:
            if all(abs(k-p)>int(0.4/HOP/2) for p in top): top.append(k)
            if len(top)==3: break
        print(f"{f[4:30]:28s} t{r['t0']:5.1f} pred {pred:6.2f} sim@pred {sim[max(0,kp-6):kp+6].max():.2f} | "+"  ".join(f"{k*2*HOP:6.2f}(bar {k*2*HOP/ (240/146)+1:5.2f}) {sim[k]:.2f}" for k in top))
