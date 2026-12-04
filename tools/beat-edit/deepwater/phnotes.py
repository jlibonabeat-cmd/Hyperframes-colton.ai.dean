"""Per frame (30 fps) of each roll take: playhead x (teal, R<12 & G+B>50, tallest column in the grid y 120-880) and
whether a note (mint) sits at the playhead; plus note-pixel count in view. Writes ph_<rec>.json."""
import json, subprocess, numpy as np, sys
from concurrent.futures import ProcessPoolExecutor
def do(f):
    W, H = 1920, 1200
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        g = np.frombuffer(b, np.uint8).reshape(H, W, 3)[120:880:2, ::2].astype(np.int16)
        B, G, R = g[..., 0], g[..., 1], g[..., 2]
        ph = (((R < 12) & (G + B > 50)) | ((B > 85) & (G > 85) & (B < 175) & (G < 175) & (R < 105) & (np.abs(B - G) < 25) & (B - R > 40))).sum(0); ph[:65] = 0; x = int(np.argmax(ph))
        nm = (G > 170) & (G - R > 50) & (B > 100) & (B < 230)
        hit = bool(nm[:, max(0, x - 3):x + 4].any()) if ph[x] > 150 else None
        ys = np.nonzero(nm.any(1))[0]
        out.append([x * 2 if ph[x] > 150 else None, hit, int(nm.sum()), int(ys.min() * 2 + 120) if len(ys) else None, int(ys.max() * 2 + 120) if len(ys) else None])
    json.dump(out, open("ph_" + f.split("/")[-1][:2] + ".json", "w")); return f
with ProcessPoolExecutor(3) as ex:
    for f in ex.map(do, sys.argv[1:]): print("done", f)
