"""Playhead x per 30fps frame for playlists (teal line), and scroll shift for follow-mode piano rolls."""
import numpy as np, subprocess, json, sys
W,H=1920,1200
def frames(f, vf="fps=30"):
    p=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-vf",vf,"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield np.frombuffer(b,np.uint8).reshape(H,W,3)
out={}
for rec,(y0,y1,x0,x1) in {"03_drums":(190,1100,830,1900),"04_final":(190,1100,830,1900)}.items():
    xs=[]
    for im in frames(f"rec/{rec}.mp4"):
        s=im[y0:y1,x0:x1].astype(int); B,G,R=s[...,0],s[...,1],s[...,2]
        m=(R<70)&(G>100)&(B>100)&(np.abs(G-B)<45)
        col=m.sum(0); i=int(col.argmax())
        xs.append(x0+i if col[i]>(y1-y0)*0.35 else None)
    out[rec]=xs; print(rec,len(xs),sum(x is not None for x in xs))
json.dump(out,open("ph_playlist.json","w"))
