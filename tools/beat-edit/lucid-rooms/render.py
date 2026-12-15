"""LUCID ROOMS (C minor, 97 BPM) — Yung Melo style story edit for @prodbyjlib.
Stages (face on top, screen below, badge on the split line):  Sample -> 808 -> Drums -> Chops,
then the drop: full-screen FL Studio for 16 bars (song bars 13-28), audio = the mp3.
Writes out/video.mp4 (no audio); audio.py builds the mix; mux in make.sh."""
import json, math, subprocess, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 97.0; BAR = 240 / BPM; STEP = BAR / 16
VAR = os.environ.get("VAR", "A")
NB = {"A": 24, "B": 27, "C": 30}[VAR]; NF = int(round(NB * BAR * FPS))
SW, SH = 1920, 1200
FH = 800; PH = H - FH          # face panel / DAW panel heights in the split
RUNS = json.load(open("runs.json"))
FACE = "extra/face_new.mp4"; FACE_T0 = 1.0; FY0 = 330   # continuous face take, source rows FY0..FY0+800
KB = 586                        # piano-roll playhead = left edge of the grid (follow mode)

PHP = json.load(open("ph_playlist.json"))
for _k, _xs in PHP.items():   # fill gaps with the nearest detected playhead
    _idx = [i for i, x in enumerate(_xs) if x is not None]
    PHP[_k] = [float(np.interp(i, _idx, [_xs[j] for j in _idx])) for i in range(len(_xs))]
def pic_t(rec, step, run=0):
    r = sorted(RUNS[f"rec/{rec}.mp4"], key=lambda r: r["t0"])[run]
    return (step - r["b"]) / r["rate"]

# view: rec, cx (or ph+track), cy, h, split
V = dict(
    SAMPLE=dict(rec="01_sample", cx=680, cy=638, h=640, wide=(453, 680, 930)),   # YouTube page (logo + "Vintage Sample Pack" title) -> zoom into the artwork
    SAMPLEF=dict(rec="01_sample", cx=680, cy=637, h=640),
    R808S=dict(rec="02_808", ph=KB, track=0.2, cy=525, h=560),
    DRUMSS=dict(rec="07_drumsolo", ph=1293, track=0.4, cy=800, h=560),  # drums-only take (no 808 track)
    CHOPSS=dict(rec="04_final", ph=1358, track=0.35, cy=520, h=400),   # tracks 3-7: sample pattern + risers
    FINAL=dict(rec="04_final", ph=1358, track=0.4, cy=710, h=820),
    HATS=dict(rec="06_hats", ph=KB, track=0.22, cy=565, h=650),
    R808=dict(rec="02_808", ph=KB, track=0.22, cy=525, h=640),
    DRUMS=dict(rec="03_drums", ph=1195, track=0.4, cy=715, h=790),
)
# shots: (bar0, bar1, view, split, source, badge); source ("t", t0) free-running or ("step", song/pattern step at bar0)
S = lambda bar: (bar - 1) * 16
SHOTS = [
    (0, 2, "SAMPLE", True, ("t", 40.0), "Sample"),
    (2, 4, "R808S", True, ("step", S(1)), "808"),
    (4, 6, "DRUMSS", True, ("step", S(18)), "Drums"),
    (6, 8, "CHOPSS", True, ("step", S(11)), "Chops"),
    (8, 12, "FINAL", False, ("step", S(13)), "Full Beat"),   # song 13-16: the drop
    (12, 14, "HATS", False, ("step", S(17)), None),          # 17-18
    (14, 16, "DRUMS", False, ("step", S(19)), None),         # 19-20
    (16, 17, "SAMPLEF", False, ("t", 13.0), None),           # 21: break, the sample alone -> back to the source
    (17, 19, "R808", False, ("step", S(1)), None),           # 22-23: the 808 clip restarts at 22 (playlist) -> pattern bars 1-2
    (19, 20, "FINAL", False, ("step", S(16)), None),         # 24 = 16
    (20, 22, "HATS", False, ("step", S(17)), None),          # 25-26 = 17-18
    (22, 24, "FINAL", False, ("step", S(19)), None),         # 27-28 = 19-20, loops
]
HOOK = None
if VAR == "B":   # Detroit-hook concept, round 3: no text; stages in the split, then the whole beat from bar 1 in one take (FINAL BEAT recording)
    V["SAMPLEW"] = dict(rec="01_sample", cx=453, cy=680, h=930, nopush=True)       # YouTube page: logo + "70s Psych Soul ... Sample Pack"
    V["INTRO"] = dict(rec="04_final", ph=1358, phpath=True, xmin=836, track=0.4, cy=455, h=560, push=0.12)   # sample clip (track 2) + tracks filling in
    SHOTS = [   # round 4: Sample -> 808 -> Drums -> Chops (last before the beat) -> the whole beat from bar 1
        (0, 1, "SAMPLEW", True, ("t", 40.0), None),
        (1, 3, "R808S", True, ("step", S(1)), None),
        (3, 5, "DRUMSS", True, ("step", S(18)), None),       # the drum pattern (drums-only playlist)
        (5, 7, "CHOPSS", True, ("step", S(9)), None),        # chops: intro bars 9-10 (before the risers)
        (7, 19, "INTRO", False, ("step", S(1)), None),        # full beat from bar 1: song 1-12
        (19, 27, "FINAL", False, ("step", S(13)), None),      # the drop, song 13-20, one take
    ]
    HOOK = "Making a Detroit beat\nbut it's with a 70s\npsych soul sample"   # Jack's wording, centred
if VAR == "C":   # Jack's story (2026-12-15): YouTube -> 808 (face on top) -> drums full screen -> Slicer chops -> whole beat from bar 1
    V["SAMPLEC"] = dict(rec="01_sample", cx=730, cy=680, h=700, wide=(453, 680, 930), hold=2.6)   # page, then ease into the sample
    V["DRUMSF"] = dict(rec="07_drumsolo", ph=1293, track=0.4, cy=690, h=820)        # every drum but the 808, full screen
    V["CHOPS"] = dict(rec="08_slicerchops", ph=1036, track=0.4, cy=525, h=720)       # Slicer chops piano roll
    V["SLICER"] = dict(rec="09_slicerapp", cx=836, cy=560, h=980)                   # Fruity Slicer window playing the chops
    V["INTROW"] = dict(rec="04_final", ph=1358, phpath=True, xmin=836, track=0.4, cy=560, h=760)
    V["INTRO"] = dict(rec="04_final", ph=1358, phpath=True, xmin=836, track=0.4, cy=455, h=560, push=0.12)
    SHOTS = [
        (0, 2, "SAMPLEC", True, ("t", 38.6), None),
        (2, 4, "R808S", True, ("step", S(1)), None),
        (4, 6, "DRUMSF", False, ("step", S(18)), None),
        (6, 10, "CHOPS", False, ("step", S(9)), None),        # song 9-12: the chops (intro)
        (10, 18, "INTRO", False, ("step", S(1)), None),       # the whole beat from bar 1 (sample)
        (18, 20, "SLICER", False, ("step", S(9)), None),      # 9-10: the chops come in, Slicer playing them
        (20, 22, "INTROW", False, ("step", S(11)), None),     # 11-12: risers
        (22, 30, "FINAL", False, ("step", S(13)), None),      # the drop, 13-20; loops back to the sample
    ]
    HOOK = "Making a Detroit beat\nbut it's with a 70s\npsych soul sample"   # Jack's wording, centred
DROP = {"A": 8, "B": 19, "C": 22}[VAR]

FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
def badge(text, size=62):
    f = ImageFont.truetype(FONT, size); x0, y0, x1, y1 = f.getbbox(text)
    pw, ph = 44, 22; w, h = x1 - x0 + 2 * pw, (y1 - y0) + 2 * ph
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2 - 4, fill=(255, 255, 255, 245))
    d.text((pw - x0, ph - y0), text, font=f, fill=(0, 0, 0, 255))
    a = np.array(im).astype(np.float32); return a[..., :3][..., ::-1].copy(), a[..., 3:] / 255.0
BADGES = {s[5]: badge(s[5]) for s in SHOTS if s[5]}
def hook_sprite(text, size=60):
    f = ImageFont.truetype(FONT, size); lines = text.split("\n"); lh = int(size * 1.22)
    ws = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]; pw, ph = 34, 26
    w, h = max(ws) + 2 * pw, lh * len(lines) + 2 * ph - (lh - size)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=30, fill=(255, 255, 255, 245))
    for i, l in enumerate(lines):
        x0, y0, x1, _ = f.getbbox(l); d.text(((w - (x1 - x0)) / 2 - x0, ph + i * lh - y0), l, font=f, fill=(0, 0, 0, 255))
    a = np.array(im).astype(np.float32); return a[..., :3][..., ::-1].copy(), a[..., 3:] / 255.0
if HOOK: BADGES["_hook"] = hook_sprite(HOOK)
HOOK_END = int(2.6 * FPS) if VAR == "C" else nrange(0, 2)[1]
def put_hook(img, alpha):
    rgb, a = BADGES["_hook"]; a = a * alpha; h, w = rgb.shape[:2]; x0 = (W - w) // 2; y0 = H // 2 - h // 2
    roi = img[y0:y0 + h, x0:x0 + w].astype(np.float32); img[y0:y0 + h, x0:x0 + w] = (roi * (1 - a) + rgb * a).astype(np.uint8)

def put_badge(img, name, cy, u_in, alpha=1.0):
    rgb, a = BADGES[name]; z = 0.82 + 0.18 * (1 - (1 - min(u_in, 1)) ** 3)
    if z != 1: rgb = cv2.resize(rgb, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); a = cv2.resize(a, (rgb.shape[1], rgb.shape[0]))[..., None]
    a = a * alpha * min(1, u_in * 2.5)
    h, w = rgb.shape[:2]; x0 = W // 2 - w // 2; y0 = int(cy - h / 2)
    roi = img[y0:y0 + h, x0:x0 + w].astype(np.float32)
    img[y0:y0 + h, x0:x0 + w] = (roi * (1 - a) + rgb * a).astype(np.uint8)

def crop(img, cx, cy, hh, oh):
    ww = hh * W / oh; cx = min(max(cx, ww / 2), SW - ww / 2); cy = min(max(cy, hh / 2), SH - hh / 2)
    s = oh / hh; M = np.float32([[s, 0, W / 2 - cx * s], [0, s, oh / 2 - cy * s]])
    return cv2.warpAffine(img, M, (W, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def fidx(n): return n  # output frame index
def nrange(b0, b1): return int(math.ceil(b0 * BAR * FPS - 1e-6)), min(NF, int(math.ceil(b1 * BAR * FPS - 1e-6)))

OUT = {"A": "out/video.mp4", "B": "out/videoB.mp4", "C": "out/videoC.mp4"}[VAR]
os.makedirs("out", exist_ok=True); TEST = os.environ.get("TEST"); os.makedirs("test", exist_ok=True)
enc = None if TEST else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", OUT], stdin=subprocess.PIPE)
# face frames for the split section (continuous take)
nface = nrange(0, max(s[1] for s in SHOTS if s[3]))[1]   # face only needed for the split shots
FVF = f"crop=1080:{FH}:0:{FY0}"
if VAR == "C":
    FVF = ("split[a][b];[a]crop=1080:1060:0:230,scale=1080:800,boxblur=18:2,eq=brightness=-0.04[bg];"
           "[b]crop=1080:1060:0:230,scale=815:800:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0")
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{FACE_T0:.3f}", "-i", FACE, "-frames:v", str(nface), "-vf", FVF,
                      "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
FACES = np.frombuffer(raw, np.uint8).reshape(-1, FH, W, 3)
report = []
for si, (b0, b1, vn, split, src, label) in enumerate(SHOTS):
    v = V[vn]; n0, n1 = nrange(b0, b1); oh = PH if split else H
    if src[0] == "t": ts = {n: src[1] + (n - n0) / FPS for n in range(n0, n1)}
    else: ts = {n: pic_t(v["rec"], src[1] + (n / FPS - b0 * BAR) / STEP) for n in range(n0, n1)}
    if TEST: ts = {n: ts[n] for n in (n0, (n0 + n1) // 2, n1 - 1)}
    tmin = min(ts.values()) - 0.05; tmax = max(ts.values()) + 0.05
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{tmin:.3f}", "-to", f"{tmax:.3f}", "-i", f"rec/{v['rec']}.mp4",
                           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    want = {}
    for n, t in ts.items(): want.setdefault(int(round((t - tmin) * 60)), []).append(n)
    def finish(n, o):
            if split:
                fu = n / max(1, nface - 1); fz = 1.0 + (0.0 if VAR == "C" else 0.06) * fu
                f = FACES[min(n, len(FACES) - 1)]
                M = np.float32([[fz, 0, 540 - 540 * fz], [0, fz, 380 - 380 * fz]])
                f = cv2.warpAffine(f, M, (W, FH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
                fr = np.vstack([f, o]); fr[FH - 3:FH + 3] = 10
                if label: put_badge(fr, label, FH, (n - n0) / 7)
                if HOOK and n < HOOK_END: put_hook(fr, min(1.0, (HOOK_END - n) / 8))
            else:
                fr = o.copy()
                if label: put_badge(fr, label, 380, (n - n0) / 7, alpha=min(1.0, max(0.0, (n0 + 148 - n) / 8)))
                if b0 == DROP and n - n0 < 4:   # soft flash on the drop
                    a = [0.35, 0.2, 0.1, 0.04][n - n0]; fr = cv2.addWeighted(fr, 1 - a, np.full_like(fr, 255), a, 0)
            if TEST: cv2.imwrite(f"test/{si:02d}_{n:04d}.jpg", cv2.resize(fr, (360, 640)))
            else: enc.stdin.write(fr.tobytes())
    order = sorted(ts); nxt = [order[0]]; last = [None]
    next_n = lambda m: order[order.index(m) + 1] if order.index(m) + 1 < len(order) else None
    outs = {}; k = 0; kmax = max(want)
    while k <= kmax:
        b = pr.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        img = np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
        for n in want.get(k, []):
            u = (n - n0) / max(1, n1 - n0 - 1); z = 1.0 + 0.05 * (u * u * (3 - 2 * u))
            if v.get("nopush"): z = 1.0
            if "push" in v: z = 1.0 + v["push"] * (u * u * (3 - 2 * u))
            if b0 == DROP or b0 == 17:          # drop / return from the break: zoom punch
                dt = (n - n0) / FPS; z *= 1 + 0.12 * math.exp(-dt / 0.12)
            hh = v["h"] / z; ww = hh * W / oh
            ph = v.get("ph", 0)
            if v.get("phpath"):
                xs = PHP[v["rec"]]; i = min(max(int(round(ts[n] * 30)), 0), len(xs) - 1)
                ph = xs[i] if xs[i] is not None else ph
            cx = ph + (0.5 - v["track"]) * ww if "ph" in v else v["cx"]; cy = v["cy"]
            if "xmin" in v: cx = max(cx, v["xmin"] + ww / 2)
            if "wide" in v:   # hold the wide YouTube page, then ease into the sample
                tt = (n - n0) / FPS; a = min(max((tt - v.get("hold", 1.2)) / 2.3, 0), 1); a = a * a * (3 - 2 * a)
                wx, wy, wh = v["wide"]; cx = wx + (v["cx"] - wx) * a; cy = wy + (v["cy"] - wy) * a
                hh = wh * (v["h"] / wh) ** a * (1 + 0.03 * tt / 5)
            outs[n] = crop(img, cx, cy, hh, oh)
            while nxt[0] in outs:
                last[0] = outs.pop(nxt[0]); finish(nxt[0], last[0]); nxt[0] = next_n(nxt[0])
        k += 1
    pr.kill()
    while nxt[0] is not None:   # source ran short: hold the last frame
        finish(nxt[0], outs.pop(nxt[0], last[0])); nxt[0] = next_n(nxt[0])
    report.append((si, vn, n0, n1, round(ts[n0], 3), round(ts[n1 - 1], 3)))
    print("shot", si, vn, n0, n1, "src", round(ts[n0], 2), "->", round(ts[n1 - 1], 2), flush=True)
if enc: enc.stdin.close(); enc.wait()
json.dump(dict(shots=report, nf=NF, bar=BAR), open(f"plan{VAR}.json", "w"))
