"""Coarse FL clock OCR over the cookup (1920x1200, FL header): every 1/FPSC s -> (t, clock B:S:T string, song_mode, playing)."""
import json, re, subprocess, sys, numpy as np, cv2, pytesseract
from concurrent.futures import ProcessPoolExecutor
FPSC = float(sys.argv[1]) if len(sys.argv) > 1 else 2
def ocr(c):
    c = c.copy(); c[:15, 118:] = c[40:44, 2:6].mean(axis=(0, 1))
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); g = cv2.normalize(g, None, 0, 255, cv2.NORM_MINMAX)
    g = cv2.resize(g, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
    _, th = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if th.mean() < 127: th = 255 - th
    inv = cv2.copyMakeBorder(cv2.erode(th, np.ones((5, 5), np.uint8)), 20, 20, 20, 20, cv2.BORDER_CONSTANT, value=255)
    txt = pytesseract.image_to_string(inv, config="--psm 7 -c tessedit_char_whitelist=0123456789:").strip()
    m = re.fullmatch(r"(\d{1,2}):(\d{2}):?(\d{2})", txt)
    if m and 1 <= int(m[2]) <= 16 and int(m[3]) < 24: return [int(m[1]), int(m[2]), int(m[3])]
    return None
def work(args):
    i, fr = args
    clock = ocr(fr[3:49, 890:1040])
    song = float(fr[30:42, 432:470, 1].mean() - fr[30:42, 432:470, 2].mean())     # green lit = song mode
    pat = float(fr[17:27, 432:470].mean())
    return i, clock, song, pat
W, H = 1920, 1200
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", "cookup.mp4", "-vf", f"fps={FPSC},crop=1920:100:0:0", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
frames = []
while True:
    b = p.stdout.read(W * 100 * 3)
    if len(b) < W * 100 * 3: break
    frames.append(np.frombuffer(b, np.uint8).reshape(100, W, 3))
print("frames", len(frames), flush=True)
out = []
with ProcessPoolExecutor(2) as ex:
    for i, clock, song, pat in ex.map(work, enumerate(frames), chunksize=32):
        out.append((i / FPSC, clock, song, pat))
json.dump(out, open("coarse_clock.json", "w")); print("done")
