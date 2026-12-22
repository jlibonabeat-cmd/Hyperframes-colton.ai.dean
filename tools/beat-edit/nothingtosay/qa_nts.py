import cv2,numpy as np,json,subprocess,sys
import sys
for V in (sys.argv[1] if len(sys.argv) > 1 else "AB"):
    p=json.load(open(f"out/plan_{V}.json")); starts=[(s[1],s[2]) for s in p["shots"]]
    pr=subprocess.Popen(["ffmpeg","-v","error","-i",f"out/NTS_{V}.mp4","-vf","scale=270:480","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
    prev=None;run=0;frozen=[];n=0;dark=[]
    while True:
        b=pr.stdout.read(270*480*3)
        if len(b)<270*480*3: break
        f=np.frombuffer(b,np.uint8).reshape(480,270,3).astype(np.int16)
        if prev is not None:
            d=np.abs(f-prev).mean(); run=run+1 if d<0.5 else 0
            if run==12: frozen.append(n)
        if f.mean()<8: dark.append(n)
        prev=f;n+=1
    dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"out/NTS_{V}.mp4"]))
    lens=[round((b-a)/30,2) for a,b in starts]
    print(V,"frames",n,"dur",dur,"shots",len(starts),"lengths",lens,"frozen",frozen,"dark",dark[:5])
