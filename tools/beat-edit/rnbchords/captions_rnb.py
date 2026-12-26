"""Captions v3 (save/share-optimised bridge copy). White pill / black Inter ExtraBold, real sharp/flat glyphs (DejaVu fallback).
Each caption is placed where no notes are drawn during its time (checked on the caption-free render), top preferred, never the bottom 25%."""
import subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
INTER = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
W, H = 1080, 1920; BAR = 240 / 113; FPS = 30
CAPS = [("Your 90s R&B chords\nsound too perfect?", 0.05, 1 * BAR - 0.05, 62),
        ("You're stuck in the scale", 1 * BAR + 0.05, 2 * BAR - 0.05, 58),
        ("The fix: one note\noutside the key", 2 * BAR + 0.05, 3 * BAR - 0.05, 58),
        ("This F\u266d isn't in C\u266f minor", 3 * BAR + 0.05, 4 * BAR - 0.05, 56),
        ("That clash = tension", 4 * BAR + 0.05, 5.5 * BAR - 0.05, 58),
        ("your ear wants it\nto move...", 5.5 * BAR + 0.05, 7 * BAR - 0.05, 58),
        ("here's the F\u266d again...", 7 * BAR + 0.05, 8 * BAR - 0.05, 58),
        ("...F\u266fm7 lands. Resolved.\nSave this for your next session", 8 * BAR + 0.05, 9 * BAR - 0.02, 50)]
CANDS = [150, 300, 1180, 1290]
def runs(s):   # split into (text, is_symbol) runs
    out = []
    for ch in s:
        sym = ch in "\u266d\u266f"
        if out and out[-1][1] == sym: out[-1][0] += ch
        else: out.append([ch, sym])
    return out
def pill(text, size, yc, path):
    fi, fs = ImageFont.truetype(INTER, size), ImageFont.truetype(SYM, int(size * 1.25))
    lines = text.split("\n"); lh = int(size * 1.22); pw, ph = 36, 24
    def lw(l): return sum((fs if sym else fi).getlength(t) for t, sym in runs(l))
    w = int(max(lw(l) for l in lines)) + 2 * pw; h = lh * len(lines) + 2 * ph - (lh - size)
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=min(30, h // 2), fill=(255, 255, 255, 245))
    for i, l in enumerate(lines):
        x = (w - lw(l)) / 2; asc = fi.getbbox("Hg")[1]
        for t, sym in runs(l):
            f = fs if sym else fi
            d.text((x, ph + i * lh - asc + (-size * 0.14 if sym else 0)), t, font=f, fill=(0, 0, 0, 255), stroke_width=(2 if sym else 0), stroke_fill=(0, 0, 0, 255)); x += f.getlength(t)
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); full.paste(card, ((W - w) // 2, yc - h // 2)); full.save(path)
    return w, h
src, dst = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, 480, 270, 3)
PK = (V[..., 2] > 200) & (V[..., 1] < 130) & (V[..., 0] > 90)
args = ["ffmpeg", "-v", "error", "-y", "-i", src]; fc = []; last = "0:v"
for i, (t, a, b, size) in enumerate(CAPS):
    w, h = pill(t, size, 960, "/tmp/probe.png")
    best = None
    for yc in CANDS:
        y0, y1 = max(0, (yc - h // 2 - 12) // 4), (yc + h // 2 + 12) // 4; x0, x1 = (W - w) // 2 // 4, (W + w) // 2 // 4
        ov = int(PK[int(a * FPS):int(b * FPS), y0:y1, x0:x1].sum())
        if best is None or ov < best[0]: best = (ov, yc)
    print(f"cap {i}: y={best[1]} note-pixels under it={best[0]}")
    p = f"out/cap{i}.png"; pill(t, size, best[1], p)
    args += ["-loop", "1", "-t", f"{b + 0.05:.2f}", "-i", p]
    fi_ = "" if i == 0 else f"fade=t=in:st={a:.2f}:d=0.10:alpha=1,"
    fo = "" if i == len(CAPS) - 1 else f",fade=t=out:st={b - 0.10:.2f}:d=0.10:alpha=1"
    fc.append(f"[{i + 1}:v]format=rgba,{fi_}trim=0:{b + 0.05:.2f}{fo}[c{i}]")
    fc.append(f"[{last}][c{i}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':format=auto[v{i}]"); last = f"v{i}"
fc.append(f"[{last}]format=yuv420p[vo]")
args += ["-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "0:a", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", dst]
subprocess.run(args, check=True); print("captions ->", dst)
