import numpy as np, cv2, subprocess
from PIL import Image, ImageDraw, ImageFont
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"; W, H = 1080, 1920
HOOKS = {"1": "Making a Detroit beat\nbut it's with a 70s\npsych soul sample",
         "2": "Turning a 70s\npsych soul sample\ninto a Detroit beat",
         "3": "This 70s psych soul\nsample became a\nDetroit beat"}
for k, text in HOOKS.items():
    f = ImageFont.truetype(FONT, 58); lines = text.split("\n"); lh = int(58 * 1.22)
    ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]; pw, ph = 34, 26
    w, h = max(ws) + 2 * pw, lh * len(lines) + 2 * ph - (lh - 58)
    card = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=30, fill=(255, 255, 255, 245))
    for i, l in enumerate(lines):
        x0, y0, x1, _ = f.getbbox(l); d.text(((w - (x1 - x0)) / 2 - x0, ph + i * lh - y0), l, font=f, fill=(0, 0, 0, 255))
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); full.paste(card, ((W - w) // 2, H // 2 - h // 2)); full.save(f"out/hook{k}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/videoD.mp4", "-loop", "1", "-t", "3.0", "-i", f"out/hook{k}.png", "-i", "out/mixD.wav",
        "-filter_complex", "[1:v]format=rgba,fade=t=out:st=2.733:d=0.267:alpha=1[h];[0:v][h]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]",
        "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
        "-af", "volume=-0.8dB,alimiter=limit=0.87:level=disabled", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", f"out/lucidE{k}.mp4"], check=True)
    print(k, "done")
