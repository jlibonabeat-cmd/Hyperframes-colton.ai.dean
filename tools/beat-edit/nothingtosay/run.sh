set -e
V=$1
rm -rf frames && VAR=$V python3 build_nts.py | tail -1
python3 assemble.py >/dev/null && python3 fin_impact.py out/base.mp4 out/NTS_$V.mp4 >/dev/null
cp plan.json out/plan_$V.json
python3 - $V <<'PY'
import cv2,numpy as np,subprocess,sys
V=sys.argv[1]
raw=subprocess.run(["ffmpeg","-v","error","-i",f"out/NTS_{V}.mp4","-vf","scale=90:160","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
ims=list(np.frombuffer(raw,np.uint8).reshape(-1,160,90,3).copy())
for i,im in enumerate(ims): cv2.putText(im,str(i),(1,9),0,0.28,(0,255,255),1)
n=len(ims); print(V,"frames",n)
while len(ims)%25: ims.append(np.zeros_like(ims[0]))
rows=[np.hstack(ims[i:i+25]) for i in range(0,len(ims),25)]
for k in range(0,len(rows),16): cv2.imwrite(f"look/{V}_all{k//16}.jpg",np.vstack(rows[k:k+16]))
PY
