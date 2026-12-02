import cv2,numpy as np,glob,json,subprocess,sys
vid=sys.argv[1]; names=sys.argv[2].split(","); rolls=set(sys.argv[3].split(","))
import shutil; shutil.rmtree("qa/fr",ignore_errors=True); import os; os.makedirs("qa/fr")
subprocess.run(["ffmpeg","-v","error","-i",vid,"-vf","scale=108:192","qa/fr/%04d.png"])
fs=sorted(glob.glob("qa/fr/*.png")); ims=[cv2.imread(f) for f in fs]
for i,im in enumerate(ims): cv2.putText(im,str(i),(2,12),0,0.4,(0,255,255),1)
for k,a in enumerate(range(0,len(ims),220)):
    sel=ims[a:a+220]
    while len(sel)%20: sel.append(np.zeros_like(sel[0]))
    cv2.imwrite(f"qa/all_{k}.jpg",np.vstack([np.hstack(sel[i:i+20]) for i in range(0,len(sel),20)]),[cv2.IMWRITE_JPEG_QUALITY,80])
p=json.load(open("plan.json")); starts=[(s[1],s[2]) for s in p["shots"]]
pr=subprocess.Popen(["ffmpeg","-v","error","-i",vid,"-vf","scale=540:960","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
prev=None; run=0; frozen=[]; issues=[]
for n in range(len(ims)):
    f=np.frombuffer(pr.stdout.read(540*960*3),np.uint8).reshape(960,540,3).astype(np.int16)
    if prev is not None:
        d=np.abs(f-prev).mean(); run=run+1 if d<0.6 else 0
        if run==11: frozen.append(n)
    prev=f
    si=max(i for i,(a,b) in enumerate(starts) if a<=n)
    if names[si] in rolls and starts[si][0]+2<=n<starts[si][1]-2:
        B,G,R=f[...,0],f[...,1],f[...,2]
        notes=(G>170)&(G-R>50)&(B>100)&(B<230)
        ph=(((R<12)&(G+B>50))|((B>85)&(G>85)&(B<175)&(G<175)&(R<105)&(np.abs(B-G)<25)&(B-R>40))).sum(0).max(); ys=np.nonzero(notes.any(1))[0]
        if notes.sum()<150 or ph<250 or (len(ys) and ys.max()>750): issues.append((n,names[si],int(notes.sum()),int(ph),int(ys.max()) if len(ys) else -1))
print(len(ims),"frames; frozen",frozen); print("roll issues",issues)
