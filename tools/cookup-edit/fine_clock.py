import json, sys, subprocess, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, ".")
from cook_clock_ocr import ocr
WINS = [(215, 300), (300, 385), (385, 465), (1060, 1185), (1230, 1295), (2078, 2122)]
FPS = 10
def grab(w):
    a, b = w
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-to", str(b), "-i", "cookup.mp4", "-vf", f"fps={FPS},crop=150:46:890:3", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 46, 150, 3)
    return [(a + i / FPS, ocr(fr[i])) for i in range(len(fr))]
out = []
with ProcessPoolExecutor(2) as ex:
    for rows in ex.map(grab, WINS):
        out += rows; print(len(rows), flush=True)
json.dump(out, open("fine_clock.json", "w")); print("done")
