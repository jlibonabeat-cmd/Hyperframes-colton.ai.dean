"""Per 16th step: is a bright note under the playhead (checked 4-8 px either side so the teal playhead line itself doesn't count)."""
import json,subprocess,numpy as np,glob,sys
RATE=147/60*4; runs=json.load(open("runs.json"))
def frame(f,t):
    b=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"])
    return np.frombuffer(b,np.uint8).reshape(1200,1920,3).astype(np.int16)
out={}
for rec in sys.argv[1:]:
    f=glob.glob(f"rec/{rec}_*.mp4")[0]; ph=json.load(open(f"ph_{rec}.json")); res=[]
    for r in runs[f]:
        for step in range(int(np.ceil(r["s0"])),int(r["s1"])):
            t=(step-r["b"])/RATE+0.02; k=int(round(t*30))
            if k>=len(ph) or ph[k][0] is None: res.append((step,None,None)); continue
            x=ph[k][0]; g=frame(f,t)[130:880]; B,G,R=g[...,0],g[...,1],g[...,2]
            nm=(G>170)&(G-R>50)&(B>100)&(B<230)
            L=nm[:,max(0,x-9):x-3].any(1); Rr=nm[:,x+4:x+10].any(1)
            rows=np.nonzero(L|Rr)[0]
            res.append((step,bool(len(rows)), int(rows.mean()+130) if len(rows) else None))
    out[rec]=res
    line={}
    for s,h,y in res: line.setdefault(s//16+1,[]).append("?" if h is None else ("x" if h else "."))
    print(rec); [print(f"  {b:3d} {''.join(v)}") for b,v in sorted(line.items())]
json.dump(out,open("hits_"+"_".join(sys.argv[1:])+".json","w"))
