import json, re, numpy as np
clk=json.load(open("clock.json")); sc=json.load(open("scan.json")); M=np.load("masks.npy")>100
BAR=240/113
pos=[]
for s in clk:
    m=re.match(r"^(\d{1,2}):?(\d{2}):?(\d{2})$", s.replace(" ",":").replace("::",":"))
    if not m: m=re.match(r"^(\d{1,2}):(\d{2})\s?(\d{2})$", s)
    if m:
        b,st,tk=map(int,m.groups())
        pos.append(b-1+(st-1)/16+tk/(24*16) if 1<=st<=16 and tk<24 else None)
    else: pos.append(None)
pos=np.array([np.nan if p is None else p for p in pos])
T=np.array([r[0] for r in sc]); notes=np.array([r[1] for r in sc]); sel=np.array([r[2] for r in sc]); white=np.array([r[3] for r in sc])
diff=np.r_[0,[(M[i]^M[i-1]).sum() for i in range(1,len(M))]]
dp=np.r_[np.nan,np.diff(pos)]
play=np.abs(dp-0.2/BAR)<0.05
# print compact timeline every 1 s
for i in range(0,len(T),5):
    w=slice(i,i+5)
    pl="".join("P" if p else ("." if not np.isnan(dp[j]) and abs(dp[j])<1e-6 else "?") for j,p in zip(range(i,i+5),play[w]))
    print(f"{T[i]:6.1f}s pos {pos[i]:5.2f} {pl} notes {notes[i]:6d} diff {int(diff[w].max()):4d} sel {int(sel[w].max()):5d} white {white[w].max():.2f}")
np.savez("timeline.npz",T=T,pos=pos,play=play,notes=notes,diff=diff,sel=sel,white=white)
