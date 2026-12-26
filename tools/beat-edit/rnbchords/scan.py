import subprocess, numpy as np, cv2, sys, json
F=sys.argv[1]; FPS=5
W,H=1920,1200
p=subprocess.Popen(["ffmpeg","-v","error","-i",F,"-vf",f"fps={FPS}","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE,bufsize=10**8)
masks=[]; rows=[]; i=0
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    im=np.frombuffer(b,np.uint8).reshape(H,W,3)
    clock=im[8:50,915:1045]; cv2.imwrite(f"clk/{i:05d}.png",cv2.resize(clock,None,fx=2,fy=2))
    roll=im[150:880,590:1900]
    bb,gg,rr=[roll[:,:,k].astype(np.int16) for k in range(3)]
    m=((rr>200)&(gg<130)&(bb>90))
    sel=((rr>220)&(gg>120)&(gg<190)&(bb<170))   # orange-ish selected notes
    white=((bb>245)&(gg>245)&(rr>245)).mean()
    ph=((rr>=240)&(gg>=170)&(gg<=215)&(bb>=190)).sum(0)
    masks.append(cv2.resize(m.astype(np.uint8)*255,(328,182),interpolation=cv2.INTER_AREA))
    rows.append([i/FPS,int(m.sum()),int(sel.sum()),round(float(white),3),int(ph.argmax()) if ph.max()>200 else -1])
    i+=1
np.save("masks.npy",np.array(masks)); json.dump(rows,open("scan.json","w"))
print("frames",i)
