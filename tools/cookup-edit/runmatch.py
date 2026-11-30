"""For every playback run: map its recorded audio (lag ~135 ms behind the clock) onto pattern steps and correlate
with the sample at the same musical position, per band. Tells which footage really plays what the sample plays."""
import json, subprocess, numpy as np
SR = 8000; BAR = 4 * 60 / 162; STEP = BAR / 16; LAG = 0.135
runs = json.load(open("runs_fine.json"))
smp = np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i","sample.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32)
def env(x, lo, hi):
    n=512; hop=64; f=np.fft.rfftfreq(n,1/SR); m=(f>=lo)&(f<=hi)
    S=np.array([np.abs(np.fft.rfft(x[i:i+n]*np.hanning(n)))[m].sum() for i in range(0,len(x)-n,hop)])
    return np.log1p(S)
# sample envelopes resampled per step-grid (8 points per step) for bars 1-12
def grid_env(x, t0_of_step, lo, hi, steps):
    e=env(x,lo,hi); te=np.arange(len(e))*64/SR+256/SR
    q=np.array([t0_of_step(s) for s in steps]); return np.interp(q,te,e)
BANDS={"bass":(30,150),"mid":(300,2500)}
out=[]
for r in runs:
    if r["t1"]-r["t0"]<1.2: continue
    a=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-ss",f"{r['t0']:.3f}","-to",f"{r['t1']+0.4:.3f}","-i","cookup.mp4","-ac","1","-ar",str(SR),"-f","f32le","-"]),np.float32)
    s0,s1=r["rate"]*r["t0"]+r["b"], r["rate"]*r["t1"]+r["b"]
    steps=np.arange(np.ceil(s0*8)/8, s1, 1/8)
    rec_t=lambda s: (s-r["b"])/r["rate"]-r["t0"]+LAG
    res={}
    for bn,(lo,hi) in BANDS.items():
        er=grid_env(a,rec_t,lo,hi,steps)
        best=(-1,None)
        for bar0 in range(0,12):                  # sample bar where pattern step 0 sits
            q=lambda s: (bar0*16+s)*STEP
            ok=(bar0*16+steps)<12*16
            if ok.sum()<len(steps)*0.9: continue
            es=grid_env(smp,q,lo,hi,steps)
            if er.std()<1e-3 or es.std()<1e-3: continue
            c=np.corrcoef(er,es)[0,1]
            if c>best[0]: best=(c,bar0)
        res[bn]=(round(best[0],2),best[1])
    out.append((r["t0"],r["t1"],round(s0,1),round(s1,1),res))
    print(f"{int(r['t0'])//60}:{int(r['t0'])%60:02d} t{r['t0']:.1f}-{r['t1']:.1f} steps {s0:5.1f}-{s1:5.1f}  bass {res['bass']}  mid {res['mid']}",flush=True)
json.dump(out,open("runmatch.json","w"))
