import json,numpy as np
RATE=155/60*4
C=json.load(open("clock.json")); runs={}
for f,rows in C.items():
    pts=[(t,(v[0]-1)*16+(v[1]-1)+v[2]/24) for t,v in rows if v]
    fixed=[];prev=None
    for t,s in pts:
        if prev:
            exp=prev[1]+RATE*(t-prev[0])
            for k in (160,-160,320):            # first digit misread (2x read as 1x etc.)
                if abs(s+k-exp)<3 and abs(s-exp)>20: s+=k;break
        fixed.append((t,s));prev=(t,s)
    out=[];cur=None
    for t,s in fixed:
        b=s-RATE*t
        if cur and abs(b-cur["bs"][-1])<0.6 and t-cur["t1"]<0.6: cur["bs"].append(b);cur["t1"]=t
        else:
            if cur: out.append(cur)
            cur=dict(t0=t,t1=t,bs=[b])
    out.append(cur)
    rr=[]
    for r in out:
        if len(r["bs"])<5: continue
        b=float(np.median(r["bs"]));rr.append(dict(t0=r["t0"],t1=r["t1"],b=b,rate=RATE,s0=b+RATE*r["t0"],s1=b+RATE*r["t1"],n=len(r["bs"])))
    # merge adjacent runs with same b
    m=[]
    for r in rr:
        if m and abs(m[-1]["b"]-r["b"])<0.6 and r["t0"]-m[-1]["t1"]<1.5: m[-1]["t1"]=r["t1"];m[-1]["s1"]=r["s1"];m[-1]["n"]+=r["n"]
        else: m.append(r)
    runs[f]=m
    print(f);[print(f"   t {r['t0']:5.1f}-{r['t1']:5.1f}  bars {r['s0']/16+1:6.2f}->{r['s1']/16+1:6.2f} n={r['n']}") for r in m]
json.dump(runs,open("runs.json","w"),indent=1)
# pass 2: run-level continuity (a whole run misread by 10/20/30 bars)
for f,m in runs.items():
    for it in range(3):
        for i in range(len(m)):
            for j in (i-1,i+1):
                if not 0<=j<len(m): continue
                a,b=m[i],m[j]
                gap=abs(a["t0"]-b["t1"]) if j<i else abs(b["t0"]-a["t1"])
                if gap>1.5: continue
                if abs(a["b"]-b["b"])<0.6: continue
                for k in (160,320,480):
                    if abs(a["b"]+k-b["b"])<1.0 and (b["n"]>a["n"] or b["s0"]>a["s0"]):
                        for key in ("b","s0","s1"): a[key]+=k
                        break
    mm=[]
    for r in m:
        if mm and abs(mm[-1]["b"]-r["b"])<0.6 and r["t0"]-mm[-1]["t1"]<1.5: mm[-1]["t1"]=r["t1"];mm[-1]["s1"]=r["s1"];mm[-1]["n"]+=r["n"]
        else: mm.append(r)
    runs[f]=mm
print("=== after pass 2")
for f,m in runs.items():
    print(f);[print(f"   t {r['t0']:5.1f}-{r['t1']:5.1f}  bars {r['s0']/16+1:6.2f}->{r['s1']/16+1:6.2f} n={r['n']}") for r in m]
json.dump(runs,open("runs.json","w"),indent=1)
