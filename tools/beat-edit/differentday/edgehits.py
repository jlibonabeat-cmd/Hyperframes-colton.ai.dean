"""Smooth-follow rolls with the playhead pinned at the grid edge: onsets = note pixels appearing in the column just right of the line."""
import json,glob,numpy as np,subprocess,sys
runs=json.load(open("runs.json"))
for rec in sys.argv[1:]:
    f=glob.glob(f"rec/{rec}_*.mp4")[0]; r=max(runs[f],key=lambda r:r["t1"]-r["t0"])
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",f"{r['t0']:.2f}","-to",f"{r['t1']:.2f}","-i",f,"-vf","fps=60,crop=8:740:95:130","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    v=[];
    while True:
        b=p.stdout.read(8*740*3)
        if len(b)<8*740*3: break
        g=np.frombuffer(b,np.uint8).reshape(740,8,3).astype(int); B,G,R=g[...,0],g[...,1],g[...,2]
        v.append(((G>170)&(G-R>50)&(B>100)&(B<230)).any(1))
    v=np.array(v); line={}
    for k in range(1,len(v)):
        new=v[k]&~v[k-1]
        # a note start: rows newly lit with no lit row at previous frame (left edge)
        if new.sum()>=6:
            t=r["t0"]+k/60; s=r["rate"]*t+r["b"]; st=int(round(s))
            line.setdefault(st//16+1,["."]*16)[st%16]="X"
    print(rec); [print(f"  {b:3d} {''.join(x)}") for b,x in sorted(line.items())]
