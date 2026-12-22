"""Burn the D captions: hook (centre) + stage pills on the split line, white pill / black Inter ExtraBold (LUCID style)."""
import subprocess, sys
from PIL import Image, ImageDraw, ImageFont
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; W, H = 1080, 1920
CAPS = [("Making a sample\nfor Don Toliver", 0.0, 2.6, 64, H // 2),
        ("Chords", 2.7, 4.45, 60, 800),
        ("Vocal chop", 4.6, 8.15, 60, 800),
        ("ShaperBox on the vocal", 8.3, 11.0, 56, 800),
        ("Now the drums + 808", 12.3, 14.7, 60, 800),
        ("Final beat", 14.85, 17.6, 64, H // 2)]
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
    fc.append(f"[{i + 1}:v]format=rgba,fade=t=in:st={a:.2f}:d=0.12:alpha=1,fade=t=out:st={b - 0.15:.2f}:d=0.15:alpha=1[c{i}]")
    fc.append(f"[{last}][c{i}]overlay=0:0:eof_action=pass:format=auto[v{i}]"); last = f"v{i}"
fc.append(f"[{last}]format=yuv420p[vo]")
args += ["-filter_complex", ";".join(fc), "-map", "[vo]", "-map", "0:a", "-c:v", "libx264", "-crf", "13", "-preset", "slow",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", dst]
subprocess.run(args, check=True); print("captions ->", dst)
