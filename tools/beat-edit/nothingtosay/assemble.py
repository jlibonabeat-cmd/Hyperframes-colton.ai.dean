import os
"""FINISH ME: assemble frames/ -> video with whip / zoom-blur transitions + damped settle shake; beat audio for the section in plan.json (0.12 s fade)."""
import json, glob, subprocess, numpy as np, cv2, math
W, H, FPS = 1080, 1920, 30
plan = json.load(open("plan.json")); NF = plan["nf"]
BAR = 4 * 60 / plan.get('bpm', 147); BAR0 = plan.get('bar0', 1)
TR_DEFAULT = {1: "cut", 2: "cut", 3: "whipH", 4: "cut", 5: "whipV", 6: "zoom", 7: "whipH", 8: "whipV", 9: "cut", 10: "zoom"}   # 1/2/4: pluck / melody / pluck note lands on the cut -> hard cut
TR = {int(k): v for k, v in plan["tr"].items()} if "tr" in plan else TR_DEFAULT
files = {}
for p in glob.glob("frames/*.png"):
    tag, si, n = p.split("/")[-1][:-4].split("_"); files[(tag, int(si), int(n))] = p
starts = {si: n0 for si, n0, n1, _, _ in plan["shots"]}
def shift(img, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]]); return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def mblur(img, x0, y0, x1, y1, k=14):
    acc = np.zeros(img.shape, np.float32)
    for u in np.linspace(0, 1, k): acc += shift(img, x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
    return (acc / k).astype(np.uint8)
def zscale(img, z):
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def zblur(img, z0, z1, k=12):
    acc = np.zeros(img.shape, np.float32)
    for z in np.linspace(z0, z1, k): acc += zscale(img, z)
    return (acc / k).astype(np.uint8)
shx = np.zeros(NF + 20); shy = np.zeros(NF + 20)
rs = np.random.default_rng(147)
for si, t in TR.items():
    if t == "cut": continue
    n0 = starts[si]; ang = rs.uniform(0, 2 * np.pi)
    for k in range(1 + (os.environ.get("SLOW") == "1"), 8 + (os.environ.get("SLOW") == "1")):
        a = 14 * math.exp(-(k - 1) / 1.8) * (1 if k % 2 else -1); ang += rs.uniform(-0.9, 0.9)
        shx[n0 + k] = a * math.cos(ang); shy[n0 + k] = a * math.sin(ang) * 0.8
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        *(["-i", os.environ["AUDIO"]] if os.environ.get("AUDIO") else ["-ss", f"{(BAR0 - 1) * BAR:.4f}", "-t", f"{NF / FPS:.4f}", "-i", "beat.mp3", "-af", f"afade=t=out:st={NF / FPS - 0.12:.3f}:d=0.12"]),
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", "out/base.mp4"], stdin=subprocess.PIPE)
for n in range(NF):
    si = max(s for s, n0 in starts.items() if n0 <= n)
    img = cv2.imread(files[("main", si, n)])
    tn = TR.get(si + 1) if si + 1 in starts and starts[si + 1] == n + 1 else None     # last frame before a cut
    ti = TR.get(si) if starts[si] == n else None
    tp = TR.get(si) if starts[si] == n - 1 else None
    SLOW = os.environ.get("SLOW") == "1"   # Jack: transitions "a tad fast" -> one extra blurred frame before and after
    if SLOW:
        tn2 = TR.get(si + 1) if si + 1 in starts and starts[si + 1] == n + 2 else None
        tq = TR.get(si) if starts[si] == n - 2 else None
        if tn2 == "whipH": img = mblur(img, 0, 0, -60, 0, 10)
        elif tn2 == "whipV": img = mblur(img, 0, 0, 0, -90, 10)
        elif tn2 == "zoom": img = zblur(img, 1.0, 1.12, 10)
        if tq == "whipH": img = mblur(img, 30, 0, 0, 0, 8)
        elif tq == "whipV": img = mblur(img, 0, 40, 0, 0, 8)
        elif tq == "zoom": img = zblur(img, 1.04, 1.0, 8)
    if tn == "whipH": img = mblur(img, 0, 0, -170, 0)
    elif tn == "whipV": img = mblur(img, 0, 0, 0, -240)
    elif tn == "zoom": img = zblur(img, 1.0, 1.35)
    if ti == "whipH": img = mblur(img, 230, 0, 80, 0)
    elif ti == "whipV": img = mblur(img, 0, 320, 0, 100)
    elif ti == "zoom": img = zblur(img, 1.35, 1.1)
    if tp == "whipH": img = mblur(img, 80, 0, 0, 0, 10)
    elif tp == "whipV": img = mblur(img, 0, 100, 0, 0, 10)
    elif tp == "zoom": img = zblur(img, 1.1, 1.0)
    if abs(shx[n]) + abs(shy[n]) > 0.5:
        img = zscale(img, 1.03); img = mblur(img, shx[n - 1], shy[n - 1], shx[n], shy[n], 10)
    enc.stdin.write(np.ascontiguousarray(img).tobytes())
enc.stdin.close(); enc.wait(); print("frames", NF)
