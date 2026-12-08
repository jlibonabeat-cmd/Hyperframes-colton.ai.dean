"""Note onsets (song 16th steps) per 808 recording, read from note rectangles: step = s_now + (x_left - playhead)/px_per_step, voted over frames.
Bright = the selected channel; ghost = other channels in the same pattern."""
import json,subprocess,numpy as np,glob,sys,cv2
runs=json.load(open("runs.json"))
def phx(g):
    B,G,R=g[...,0],g[...,1],g[...,2]
    p=(((R<12)&(G+B>50))|((B>85)&(G>85)&(B<175)&(G<175)&(R<105)&(np.abs(B-G)<25)&(B-R>40))).sum(0); p[:85]=0
    x=int(np.argmax(p)); return x if p[x]>300 else None
def comps(m,ph):
    m=m.astype(np.uint8); 
    if ph is not None: m[:,max(ph-6,0):ph+7]=(m[:,max(ph-7,0)]&m[:,min(ph+7,1919)])[:,None]
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,9),np.uint8))
    n,_,st,_=cv2.connectedComponentsWithStats(m)
    return [(x,y,w,h) for x,y,w,h,a in st[1:] if w>=6 and 8<=h<=45 and x>=89]
def run(rec, pxs, every=0.25):
    f=glob.glob(f"rec/{rec}_*.mp4")[0]; votes={"b":{},"g":{}}
    for r in runs[f]:
        if r["t1"]-r["t0"]<3: continue
        for t in np.arange(r["t0"]+0.1,r["t1"]-0.05,every):
            b=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f,"-frames:v","1","-f","rawvideo","-pix_fmt","bgr24","-"])
            g=np.frombuffer(b,np.uint8).reshape(1200,1920,3).astype(np.int16)[140:880]; x=phx(g)
            if x is None: continue
            B,G,R=g[...,0],g[...,1],g[...,2]; s_now=r["rate"]*t+r["b"]
            for key,m in (("b",(G>170)&(G-R>50)&(B>100)&(B<230)),("g",(np.abs(R-G)<9)&(np.abs(G-B)<9)&(R>50)&(R<82))):
                for (nx,ny,nw,nh) in comps(m,x):
                    st=int(round(s_now+(nx-x)/pxs)); en=st+max(1,int(round(nw/pxs)))
                    if r["s0"]-1<=st<=r["s1"]+1:
                        votes[key].setdefault(st,[]).append((en-st,ny))
    out={}
    for key in "bg":
        out[key]={s:(int(np.median([d for d,_ in v])),int(np.median([y for _,y in v]))) for s,v in votes[key].items() if len(v)>=2}
    return out
if __name__=="__main__":
    rec,pxs=sys.argv[1],float(sys.argv[2]); o=run(rec,pxs)
    json.dump({k:{str(s):v for s,v in d.items()} for k,d in o.items()},open(f"lay_{rec}.json","w"))
    allb=sorted(o["b"]); 
    for key in "bg":
        line={}
        for s,(d,y) in o[key].items(): line.setdefault(s//16+1,["."]*16)[s%16]="X" if key=="b" else "g"
        print(rec,key); [print(f"  {b:3d} {''.join(v)}") for b,v in sorted(line.items())]
