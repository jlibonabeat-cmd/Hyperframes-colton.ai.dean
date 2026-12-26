"""Remove FL's metronome from the live-take audio: subtract a median click template at every beat (accent on downbeats)."""
import numpy as np, subprocess, sys
SRC="/mnt/user-data/uploads/2026-12-26_16-47-49.mp4"; sr=48000; BEAT=60/113
A0, A1 = 4.6, 23.0
raw=subprocess.run(["ffmpeg","-v","error","-ss",str(A0),"-i",SRC,"-t",str(A1-A0),"-vn","-ac","2","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
x=np.frombuffer(raw,np.float32).reshape(-1,2).copy()
m=x.mean(1); hp=np.diff(m,prepend=0)
# click onsets: strongest hp transient near each predicted beat
e=np.abs(hp); first=np.argmax(e[:int(0.8*sr)])
L=int(0.045*sr); pre=int(0.003*sr)
ons=[]; t=first
while t+L < len(m):
    w=slice(max(0,t-int(0.012*sr)), t+int(0.012*sr)); ons.append(w.start+int(np.argmax(e[w]))); t=ons[-1]+int(round(BEAT*sr))
ons=np.array(ons); amp=np.array([e[o] for o in ons])
ph4=np.arange(len(ons))%4; dbp=max(range(4),key=lambda k: np.median(amp[ph4==k])); acc=ph4==dbp   # downbeat accents by bar position
print("downbeat phase",dbp if "dbp" in dir() else None); print("clicks",len(ons),"accents",acc.sum(),"spacing ms",np.round(np.diff(ons)[:6]/sr*1000,1))
x0=x.copy()
for grp in (acc,~acc):
    oo=ons[grp].copy()
    for it in range(3):
        segs=np.stack([x0[o-pre:o-pre+L] for o in oo]); tmpl=np.median(segs,0)
        # re-align each click to the template (+-24 samples)
        for j,o in enumerate(oo):
            best=max(range(-24,25),key=lambda d: float((x0[o+d-pre:o+d-pre+L]*tmpl).sum()))
            oo[j]=o+best
    segs=np.stack([x0[o-pre:o-pre+L] for o in oo]); tmpl=np.median(segs,0)
    for o in oo:
        seg=x0[o-pre:o-pre+L]; g=np.clip((seg*tmpl).sum()/((tmpl*tmpl).sum()+1e-9),0.7,1.3)
        x[o-pre:o-pre+L]-=g*tmpl
x.astype(np.float32).tofile("out/take_declicked.f32")
open("out/take_declicked.txt","w").write(f"{A0} {sr}")
hp2=np.diff(x.mean(1),prepend=0)
def prof(h):
    ee=np.array([np.sqrt((h[i:i+480]**2).mean()) for i in range(0,len(h)-480,480)]); ph=((np.arange(len(ee))*0.01)%BEAT/BEAT*53).astype(int)
    p=np.array([np.median(ee[ph==j]) for j in range(53)]); return round(p.max()/np.median(p),1)
print("beat-folded click ratio before",prof(hp),"after",prof(hp2))
# second stage: duck the band above 2.5 kHz for 30 ms at each click (the pads carry little up there)
from scipy.signal import butter, sosfiltfilt
sos=butter(4,2500,btype="high",fs=sr,output="sos")
hi=sosfiltfilt(sos,x,axis=0); lo=x-hi
g=np.ones(len(x),np.float32); r=int(0.005*sr); dur=int(0.030*sr)
for o in ons:
    a=o-pre-r; env=np.r_[np.linspace(1,0.12,r),np.full(dur,0.12),np.linspace(0.12,1,r)]
    seg=slice(max(0,a),min(len(g),a+len(env))); g[seg]=np.minimum(g[seg],env[:seg.stop-seg.start])
x=(lo+hi*g[:,None]).astype(np.float32)
x.tofile("out/take_declicked.f32")
print("after duck ratio",prof(np.diff(x.mean(1),prepend=0)))
