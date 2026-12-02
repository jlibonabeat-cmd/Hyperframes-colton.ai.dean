"""Per half-beat: note pixels inside each view's crop (as the build frames it, push ignored) + playhead in crop + note-edit check."""
import os, sys, json, numpy as np, subprocess
os.environ.setdefault("SEC", "1")
src = open("build_dark.py").read(); src = src[:src.index("os.makedirs(\"frames\"")]
exec(src)
views = sys.argv[1].split(","); b0, b1 = float(sys.argv[2]), float(sys.argv[3])
for vn in views:
    v = V[vn]; clip = v["clip"]; row = []; prev = None
    for beat in np.arange((b0 - 1) * 4, (b1 - 1) * 4, 0.5):
        tau = beat * BEAT - T0
        ts = src_time(clip, tau, 0, v.get("run"))
        b = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", f"rec/{clip}.mp4", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"])
        img = np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
        cx, cy, hh, ang, _ = camera((0, 32, vn, {}), max(tau, 0), ts)
        ww = hh * ((W / (H - FH)) if v.get("split") else 9 / 16)
        x0, x1 = int(max(0, cx - ww / 2)), int(min(SW, cx + ww / 2)); y0, y1 = int(max(0, cy - hh / 2)), int(min(SH, cy + hh / 2))
        g = img[y0:y1, x0:x1].astype(np.int16); B, G, R = g[..., 0], g[..., 1], g[..., 2]
        nm = ((G > 170) & (G - R > 50) & (B > 100) & (B < 230)).sum()
        row.append(f"{beat / 4 + 1:.3g}:{nm // 100}")
    print(vn, " ".join(row))
