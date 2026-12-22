"""Light FL theme: per frame (30 fps) playhead x = rightmost column of the pink playhead band (R>=248, 185<=G<=214, B>=232)
in the grid rows; plus a note-pixel count (pink notes R>=230, G<120) for edit detection."""
import json, subprocess, numpy as np, sys
for f in sys.argv[1:]:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", "fps=30,crop=1400:600:500:250,scale=700:150:flags=neighbor", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    out = []; prev = None
    while True:
        b = p.stdout.read(700 * 150 * 3)
        if len(b) < 700 * 150 * 3: break
        im = np.frombuffer(b, np.uint8).reshape(150, 700, 3).astype(int)
        B, G, R = im[..., 0], im[..., 1], im[..., 2]
        m = (R >= 245) & (G >= 180) & (G <= 216) & (B >= 200) & (R - G >= 30)
        c = m.sum(0); xs = np.nonzero(c >= 90)[0]
        x = int(xs.max() * 2 + 500 + 1) if len(xs) else None
        notes = ((R >= 225) & (G < 120) & (B > 120)).astype(np.uint8)
        nd = int(np.abs(notes.astype(int) - prev).sum()) if prev is not None else 0
        prev = notes.astype(int); out.append([x, False, int(notes.sum()), nd])
    key = f.split("/")[-1][:2]; json.dump(out, open(f"ph_{key}.json", "w"))
    xs = [o[0] for o in out]
    print(f, len(out), "ph found", sum(v is not None for v in xs), " ".join(f"{i/30:.0f}:{xs[i]}" for i in range(0, len(xs), 30)))
