"""Captions for the R&B chords reel: white pill / black Inter ExtraBold, top of frame (clear of the notes and the IG UI)."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; W, H = 1080, 1920
BAR = 240 / 113
CAPS = [("Your 90s R&B chords\nsound too perfect?", 0.05, 1 * BAR - 0.05, 62, 215),
        ("You're stuck inside the scale", 1 * BAR + 0.05, 2 * BAR - 0.05, 56, 200),
        ("Break out of it:\nC# minor \u2192 C# major", 2 * BAR + 0.05, 3 * BAR - 0.05, 58, 215),
        ("That E# (FL calls it F)\nisn't in C# minor", 3 * BAR + 0.05, 4 * BAR - 0.05, 56, 215),
        ("E# sits a half step\nbelow F#", 4 * BAR + 0.05, 5.5 * BAR - 0.05, 58, 215),
        ("so your ear wants\nit to rise", 5.5 * BAR + 0.05, 7 * BAR - 0.05, 58, 215),
        ("here's the E# again...", 7 * BAR + 0.05, 8 * BAR - 0.05, 58, 200),
        ("...F#m7 lands.\nResolved.", 8 * BAR + 0.05, 9 * BAR - 0.02, 62, 215)]
def pill(text, size, yc, path):
    f = ImageFont.truetype(FONT, size); lines = text.split("\n"); lh = int(size * 1.22)
    ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]; pw, ph = 36, 24
    w, h = max(ws) + 2 * pw, lh * len(lines) + 2 * ph - (lh - size)
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=min(30, h // 2), fill=(255, 255, 255, 245))
    for i, l in enumerate(lines):
        x0, y0, x1, _ = f.getbbox(l); d.text(((w - (x1 - x0)) / 2 - x0, ph + i * lh - y0), l, font=f, fill=(0, 0, 0, 255))
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); full.paste(card, ((W - w) // 2, yc - h // 2)); full.save(path)
src, dst = sys.argv[1], sys.argv[2]
args = ["ffmpeg", "-v", "error", "-y", "-i", src]; fc = []; last = "0:v"
for i, (t, a, b, size, yc) in enumerate(CAPS):
    p = f"out/cap{i}.png"; pill(t, size, yc, p)
    args += ["-loop", "1", "-t", f"{b + 0.05:.2f}", "-i", p]
    fi = "" if i == 0 else f"fade=t=in:st={a:.2f}:d=0.10:alpha=1,"
    fo = "" if i == len(CAPS) - 1 else f",fade=t=out:st={b - 0.10:.2f}:d=0.10:alpha=1"
    fc.append(f"[{i + 1}:v]format=rgba,{fi}trim=0:{b + 0.05:.2f}{fo}[c{i}]".replace(",trim", ",trim") if True else "")
    fc.append(f"[{last}][c{i}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})':format=auto[v{i}]"); last = f"v{i}"
fc.append(f"[{last}]format=yuv420p[vo]")
args += ["-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "0:a", "-c:v", "libx264", "-crf", "14", "-preset", "slow",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", dst]
subprocess.run(args, check=True); print("captions ->", dst)
