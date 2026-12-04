import json,subprocess,numpy as np,cv2,sys
RATE=153/60*4; runs=json.load(open("runs.json"))
f=sys.argv[1]; ri=int(sys.argv[2]); b0=float(sys.argv[3]); b1=float(sys.argv[4]); stepb=float(sys.argv[5]); out=sys.argv[6]
r=runs[f][ri]; ims=[]
for bar in np.arange(b0,b1,stepb):
    t=((bar-1)*16-r["b"])/RATE
    if t<r["t0"]-0.05 or t>r["t1"]+0.05: continue
    b=subprocess.check_output(["ffmpeg","-v","error","-ss",f"{t:.3f}","-i",f,"-frames:v","1","-vf","scale=480:300","-f","rawvideo","-pix_fmt","bgr24","-"])
    im=np.frombuffer(b,np.uint8).reshape(300,480,3).copy(); cv2.putText(im,f"bar {bar:.2f} t{t:.1f}",(5,295),0,0.55,(0,255,255),2); ims.append(im)
while len(ims)%4: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+4]) for i in range(0,len(ims),4)]),[cv2.IMWRITE_JPEG_QUALITY,78])
