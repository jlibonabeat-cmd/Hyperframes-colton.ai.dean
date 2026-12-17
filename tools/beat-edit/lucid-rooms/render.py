"""LUCID ROOMS (C minor, 97 BPM) — Yung Melo style story edit for @prodbyjlib.
Stages (face on top, screen below, badge on the split line):  Sample -> 808 -> Drums -> Chops,
then the drop: full-screen FL Studio for 16 bars (song bars 13-28), audio = the mp3.
Writes out/video.mp4 (no audio); audio.py builds the mix; mux in make.sh."""
import json, math, subprocess, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 97.0; BAR = 240 / BPM; STEP = BAR / 16
VAR = os.environ.get("VAR", "A")
NB = {"A": 24, "B": 27, "C": 30, "D": 30, "F": 19, "G": 19, "H": 18.75}[VAR]; NF = int(round(NB * BAR * FPS))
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
if VAR in ("D", "F", "G", "H"):   # round 5: engaged face take, captions per stage, Slicer window popped into the chops; macro TBC
    V["SAMPLEC"] = dict(rec="01_sample", cx=730, cy=680, h=700, wide=(453, 680, 930), hold=2.4, zdur=1.6)
    V["DRUMSF"] = dict(rec="07_drumsolo", ph=1293, track=0.4, cy=690, h=820)
    V["CHOPS"] = dict(rec="08_slicerchops", ph=1036, track=0.4, cy=525, h=720)
    V["INTROW"] = dict(rec="04_final", ph=1358, phpath=True, xmin=836, track=0.4, cy=560, h=760)
    V["INTRO"] = dict(rec="04_final", ph=1358, phpath=True, xmin=836, track=0.4, cy=455, h=560, push=0.12)
    SHOTS = [
        (0, 2, "SAMPLEC", True, ("t", 38.6), "Looking for sample"),
        (2, 4, "R808S", True, ("step", S(1)), "808 pattern"),
        (4, 6, "DRUMSF", False, ("step", S(18)), "Drum pattern"),
        (6, 10, "CHOPS", False, ("step", S(9)), "Sample chops"),
        (10, 18, "MACROIN", False, ("step", S(1)), "Final beat"),  # new macro: tight on the sample, zooming out to the whole playlist
        (18, 22, "MACRO", False, ("step", S(9)), "Final beat"),
        (22, 30, "MACROW", False, ("step", S(13)), "Final beat"),   # the drop: whole playlist width
    ]
    if os.environ.get("BEAT9"):
        NB = 22; NF = int(round(NB * BAR * FPS))
        SHOTS = SHOTS[:4] + [(10, 14, "MACRO", False, ("step", S(9)), "Final beat"), (14, 22, "MACROW", False, ("step", S(13)), "Final beat")]
    V["MACRO"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.4, cy=600, h=960)
    V["MACROW"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.42, cy=622, h=1000)   # full-height crop, no blur panel
    V["MACROIN"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.4, cy=600, h=960, zoomfrom=(430, 470))
    HOOK = "Making a Detroit beat\nbut it's with a 70s\npsych soul sample"
    FACE_T0 = 22.0          # nodding along, engaged
    PIP = dict(shot="CHOPS", from_bar=8, rec="09_slicerapp", box=(570, 205, 540, 560), out=(173, 1080, 734, 762))
if VAR == "F":   # v7 re-cut (Jack's brief 2026-12-15): ~47 s, full beat at 17 s, a change every <=4 s, loops to the hook
    V["DROPS"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.4, cy=620, h=760)
    V["MACROZ"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.5, cy=622, h=1000, zoomto=(560, 430))
    V["SLICERF"] = dict(rec="09_slicerapp", cx=836, cy=560, h=980)
    V["SAMPLEZ"] = dict(rec="01_sample", cx=730, cy=680, h=700, nopush=True)
    V["SAMPLEW"] = dict(rec="01_sample", cx=453, cy=680, h=930, nopush=True)
    SHOTS = [
        (0, 2, "SAMPLEC", True, ("t", 38.6), "Looking for sample", dict(face=22.0)),
        (2, 3, "R808S", True, ("step", S(1)), "808 pattern", dict(face=22.0 + 2 * BAR)),
        (3, 5, "DRUMSF", False, ("step", S(18)), "Drum pattern"),
        (5, 7, "CHOPS", False, ("step", S(11)), "Sample chops"),          # song 11-12, Slicer pops in on bar 12
        (7, 8, "DROPS", True, ("step", S(13)), "Final beat", dict(face=22.0 + 3 * BAR)),   # the drop: face on the first downbeat
        (8, 9, "SLICERF", False, ("step", S(14)), "Final beat"),         # plugin close-up
        (9, 10, "CHOPS", False, ("step", S(15)), "Final beat"),           # the chops inside the full beat
        (10, 11, "MACROZ", False, ("step", S(16)), "Final beat"),        # push in on the playhead
        (11, 12, "DRUMS", False, ("step", S(17)), "Final beat"),
        (12, 13, "HATS", False, ("step", S(18)), "Final beat"),
        (13, 14, "MACROW", False, ("step", S(19)), "Final beat"),
        (14, 15, "DRUMS", False, ("step", S(20)), "Final beat"),
        (15, 16, "SAMPLEZ", True, ("t", 41.0), "Final beat", dict(face=35.0)),   # song 21: the sample alone
        (16, 17, "R808", False, ("step", S(1)), "Final beat"),           # song 22: the 808 clip restarts
        (17, 18.25, "MACROW", False, ("step", S(23)), "Final beat"),
        (18.25, 19, "SAMPLEW", True, ("t", 41.0), None, dict(face=22.0 - 0.75 * BAR)),   # matches the opening frame -> loops into the hook
    ]
    PIP = dict(shot="CHOPS", from_bar=6, rec="09_slicerapp", box=(570, 205, 540, 560), out=(173, 1080, 734, 762))
if VAR in ("G", "H"):   # v8 (Jack's brief 2026-12-15): longer sample badge, pre-drop gap, nod on the drop, break at ~30 s, seamless loop
    V["DROPS"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.4, cy=620, h=760)
    V["MACROZ"] = dict(rec="10_macro", ph=1188, phpath=True, xmin=826, track=0.5, cy=622, h=1000, zoomto=(560, 430))
    V["SLICERF"] = dict(rec="09_slicerapp", cx=836, cy=560, h=980)
    V["SAMPLEZ"] = dict(rec="01_sample", cx=730, cy=680, h=700, nopush=True)
    V["SAMPLEW"] = dict(rec="01_sample", cx=453, cy=680, h=930, nopush=True)
    YT0 = 39.0                       # opening point in the YouTube take (player controls gone)
    SHOTS = [
        (0, 2.5, "SAMPLEC", True, ("t", YT0), "Looking for sample", dict(face=22.0, until=4.0)),
        (2.5, 3.5, "R808S", True, ("step", S(1)), "808 pattern", dict(face=22.0 + 2.5 * BAR)),
        (3.5, 5, "DRUMSF", False, ("step", S(18)), "Drum pattern"),
        (5, 7, "CHOPS", False, ("step", S(11)), "Sample chops"),            # song 11-13; audio gap on the last beat
        (7, 8, "DROPS", True, ("step", S(13)), "Final beat", dict(face=31.63 - 2 / 30, punch=0.08)),  # nod bottom 2 frames after the hit
        (8, 9.25, "SLICERF", False, ("step", S(14)), "Final beat"),       # song 15 has no kick on 1 -> cut on the beat-2 snare (Slicer take ends at 15.6)
        (9.25, 11, "CHOPS", False, ("step", S(15) + 4), "Final beat", dict(punch_at=10)),   # small punch on the bar-16 kick
        (11, 12, "DRUMS", False, ("step", S(20)), "Final beat"),
        (12, 13, "SAMPLEZ", True, ("t", 41.0), "Final beat", dict(face=35.0)),   # song 21: sample alone (second peak)
        (13, 14.75, "MACROW", False, ("step", S(22)), "Final beat", dict(punch_at=14.25)),   # drums back (punch); song 23 has no kick on 1
        (14.75, 16, "MACROZ", False, ("step", S(23) + 12), "Final beat"),
        (16, 17, "HATS", False, ("step", S(17)), "Final beat"),           # song 25 = 17
        (17, 18.5, "DRUMS", False, ("step", S(18)), "Final beat"),        # song 26-27.5 = 18-19.5
        (18.5, 19, "SAMPLEW", True, ("t", YT0 - 0.5 * BAR), None, dict(face=22.0 - 0.5 * BAR)),   # flows into frame 0
    ]
    PIP = dict(shot="CHOPS", from_bar=6, rec="09_slicerapp", box=(570, 205, 540, 560), out=(173, 1080, 734, 762))
if VAR == "H":   # v9.1 trial reel (Jack 2026-12-17): drop flash-forward, sample to ~0:07, 808 2 bars, drums 4, chops 2, final beat 8 (song 13-20) -> loops to the drop
    V["SAMPLEH"] = dict(rec="01_sample", cx=730, cy=680, h=700, wide=(453, 680, 930), hold=0.9, zdur=1.2)
    V["R808H"] = dict(V["R808"], track=0.02); V["HATSH"] = dict(V["HATS"], track=0.02); V["DRUMSH"] = dict(V["DRUMSF"], cy=650, h=800)   # keyboard out of the crop
    SHOTS = [
        (0, 1, "DROPS", True, ("step", S(13)), None, dict(face=21.83 - 2 / 30, punch=0.08)),          # flash-forward: the drop + nod; song 20 loops into it
        (1, 2.75, "SAMPLEH", True, ("t", YT0), "Sample: Reflections", dict(face=21.77 + BAR)),
        (2.75, 3.75, "R808S", True, ("step", S(1)), "808 pattern", dict(face=21.77 + 2.75 * BAR)),
        (3.75, 4.75, "R808H", False, ("step", S(2)), "808 pattern"),
        (4.75, 6.75, "DRUMSH", False, ("step", S(17)), "Drum pattern"),
        (6.75, 7.75, "DRUMS", True, ("step", S(19)), "Drum pattern", dict(face=26.2)),
        (7.75, 8.75, "DRUMSH", False, ("step", S(20)), "Drum pattern"),
        (8.75, 9.75, "CHOPS", False, ("step", S(11)), "Sample chops"),
        (9.75, 10.75, "SLICERF", False, ("step", S(12)), "Sample chops"),
        (10.75, 11.75, "DROPS", True, ("step", S(13)), "Final beat", dict(face=31.63 - 2 / 30, punch=0.08)),
        (11.75, 13, "SLICERF", False, ("step", S(14)), "Final beat"),          # song 15 has no kick on 1 -> cut on the beat-2 snare
        (13, 14.75, "CHOPS", False, ("step", S(15) + 4), "Final beat"),
        (14.75, 15.75, "MACROW", False, ("step", S(17)), "Final beat"),
        (15.75, 16.75, "HATSH", False, ("step", S(18)), "Final beat"),
        (16.75, 17.75, "MACROZ", False, ("step", S(19)), "Final beat"),
        (17.75, 18.75, "DRUMS", False, ("step", S(20)), "Final beat"),
    ]
    PIP = None
DROP = {"A": 8, "B": 19, "C": 22, "D": 14 if os.environ.get("BEAT9") else 22, "F": 7, "G": 7, "H": 10.75}[VAR]

PIP = globals().get("PIP")
EXTRA = [("Sample: Reflections", int(3.6 * FPS), int(2 * BAR * FPS), 1380)] if VAR in ("D", "F") else [("Sample: Reflections", int(4.0 * FPS), int(2.5 * BAR * FPS), 1380)] if VAR == "G" else []   # clear of the Reels caption/UI zone
FIRST = {}
for _s in SHOTS:
    if _s[5] and _s[5] not in FIRST: FIRST[_s[5]] = int(math.ceil(_s[0] * BAR * FPS - 1e-6))
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
def badge(text, size=62):
    f = ImageFont.truetype(FONT, size); x0, y0, x1, y1 = f.getbbox(text)
    pw, ph = 44, 22; w, h = x1 - x0 + 2 * pw, (y1 - y0) + 2 * ph
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2 - 4, fill=(255, 255, 255, 245))
    d.text((pw - x0, ph - y0), text, font=f, fill=(0, 0, 0, 255))
    a = np.array(im).astype(np.float32); return a[..., :3][..., ::-1].copy(), a[..., 3:] / 255.0
BADGES = {s[5]: badge(s[5]) for s in SHOTS if s[5]}
for _x in EXTRA: BADGES[_x[0]] = badge(_x[0], 72 if VAR == "G" else 62)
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
HOOK_END = int(2.6 * FPS) if VAR == "C" else int(3.0 * FPS) if VAR in ("D", "F", "G", "H") else nrange(0, 2)[1]
def put_hook(img, alpha):
    if os.environ.get("NOHOOK"): return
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

OUT = {"A": "out/video.mp4", "B": "out/videoB.mp4", "C": "out/videoC.mp4", "D": "out/videoD9.mp4" if os.environ.get("BEAT9") else "out/videoD.mp4", "F": "out/videoF.mp4", "G": "out/videoG.mp4", "H": "out/videoH.mp4"}[VAR]
PIPF = {}
if PIP:
    pn0 = int(math.ceil(PIP["from_bar"] * BAR * FPS - 1e-6))
    _sh = [x for x in SHOTS if x[2] == PIP["shot"]][0]; pn1 = int(math.ceil(_sh[1] * BAR * FPS - 1e-6))
    _ts = {n: pic_t(PIP["rec"], _sh[4][1] + (n / FPS - _sh[0] * BAR) / STEP) for n in range(pn0, pn1)}
    _t0 = min(_ts.values()) - 0.05; x, y, w, h = PIP["box"]; ox, oy, ow, oh2 = PIP["out"]
    _raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{_t0:.3f}", "-t", f"{max(_ts.values()) - _t0 + 0.1:.3f}", "-i", f"rec/{PIP['rec']}.mp4",
                           "-vf", f"crop={w}:{h}:{x}:{y},scale={ow}:{oh2}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    _fr = np.frombuffer(_raw, np.uint8).reshape(-1, oh2, ow, 3)
    for n, t in _ts.items(): PIPF[n] = _fr[min(int(round((t - _t0) * 60)), len(_fr) - 1)]
    _m = np.zeros((oh2, ow), np.uint8); cv2.rectangle(_m, (14, 14), (ow - 15, oh2 - 15), 255, -1)
    _m = cv2.GaussianBlur(cv2.dilate(_m, np.ones((15, 15), np.uint8)), (0, 0), 1.2); PIPM = (_m.astype(np.float32) / 255)[..., None]
    _sh2 = cv2.GaussianBlur(cv2.copyMakeBorder(_m, 30, 30, 30, 30, cv2.BORDER_CONSTANT), (0, 0), 14).astype(np.float32) / 255 * 0.6
def put_pip(fr, n):
    if n not in PIPF: return
    ox, oy, ow, oh2 = PIP["out"]; u = min(1.0, (n - min(PIPF)) / 8); u = 1 - (1 - u) ** 3; z = 0.86 + 0.14 * u
    img = PIPF[n]; m = PIPM; sh = _sh2
    if z < 1:
        img = cv2.resize(img, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); m = cv2.resize(m, (img.shape[1], img.shape[0]))[..., None]
        sh = cv2.resize(sh, (img.shape[1] + 60, img.shape[0] + 60))
    h, w = img.shape[:2]; x0 = ox + (ow - w) // 2; y0 = oy + (oh2 - h) // 2
    reg = fr[y0 - 30 + 18:y0 + h + 30 + 18, x0 - 30:x0 + w + 30].astype(np.float32)   # drop shadow
    a = sh[:reg.shape[0], :reg.shape[1], None] * u
    fr[y0 - 30 + 18:y0 + h + 30 + 18, x0 - 30:x0 + w + 30] = (reg * (1 - a)).astype(np.uint8)
    roi = fr[y0:y0 + h, x0:x0 + w].astype(np.float32); a = m * u
    fr[y0:y0 + h, x0:x0 + w] = (roi * (1 - a) + img.astype(np.float32) * a).astype(np.uint8)
os.makedirs("out", exist_ok=True); TEST = os.environ.get("TEST"); os.makedirs("test", exist_ok=True)
enc = None if TEST else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", OUT], stdin=subprocess.PIPE)
# face frames for the split section (continuous take)
nface = nrange(0, 3)[1] if VAR in ("F", "G", "H") else nrange(0, max(s[1] for s in SHOTS if s[3]))[1]   # face only needed for the split shots
FVF = f"crop=1080:{FH}:0:{FY0}"
if VAR in ("C", "D", "F", "G", "H"):
    FVF = ("split[a][b];[a]crop=1080:1060:0:230,scale=1080:800,boxblur=18:2,eq=brightness=-0.04[bg];"
           "[b]crop=1080:1060:0:230,scale=815:800:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0")
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{FACE_T0:.3f}", "-i", FACE, "-frames:v", str(nface), "-vf", FVF,
                      "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
FACES = np.frombuffer(raw, np.uint8).reshape(-1, FH, W, 3)
report = []
def load_face(t0, nfr):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", FACE, "-frames:v", str(nfr), "-vf", FVF,
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, FH, W, 3)
for si, _sh in enumerate(SHOTS):
    b0, b1, vn, split, src, label = _sh[:6]; opt = _sh[6] if len(_sh) > 6 else {}
    SHOTFACE = load_face(opt["face"], nrange(b0, b1)[1] - nrange(b0, b1)[0] + 2) if (split and "face" in opt) else None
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
                fu = n / max(1, nface - 1); fz = 1.0 + (0.0 if VAR in ("C", "D", "F", "G", "H") else 0.06) * fu
                if opt.get("punch"): fz *= 1 + opt["punch"] * math.exp(-((n - n0) / FPS) / 0.18)
                f = SHOTFACE[min(n - n0, len(SHOTFACE) - 1)] if SHOTFACE is not None else FACES[min(n, len(FACES) - 1)]
                M = np.float32([[fz, 0, 540 - 540 * fz], [0, fz, 380 - 380 * fz]])
                f = cv2.warpAffine(f, M, (W, FH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
                fr = np.vstack([f, o]); fr[FH - 3:FH + 3] = 10
                for (xl, xa, xb, xy) in EXTRA:
                    if xa <= n < xb: put_badge(fr, xl, xy, (n - xa) / 7)
                if label and (not HOOK or n >= HOOK_END) and n < opt.get("until", 1e9) * FPS: put_badge(fr, label, H // 2 if label == "Final beat" else FH, (n - max(n0, HOOK_END if HOOK and n0 == 0 else n0)) / 7)
                if HOOK and n < HOOK_END: put_hook(fr, min(1.0, (HOOK_END - n) / 8))
            else:
                fr = o.copy()
                if PIP and vn == PIP["shot"] and n >= nrange(PIP["from_bar"], 99)[0]: put_pip(fr, n)
                if label: put_badge(fr, label, (H // 2 if label == "Final beat" else 300) if VAR in ("D", "F", "G", "H") else 380, (n - FIRST.get(label, n0)) / 7,
                                    alpha=1.0 if VAR in ("D", "F", "G", "H") else min(1.0, max(0.0, (n0 + 148 - n) / 8)))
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
            if "punch_at" in opt and n / FPS >= opt["punch_at"] * BAR: z *= 1 + 0.06 * math.exp(-(n / FPS - opt["punch_at"] * BAR) / 0.12)
            if "push" in v: z = 1.0 + v["push"] * (u * u * (3 - 2 * u))
            if "zoomto" in v:     # push in on the playhead over the shot
                cy1, h1 = v["zoomto"]; e = u * u * (3 - 2 * u)
                zcy = v["cy"] + (cy1 - v["cy"]) * e; z = v["h"] / (v["h"] * (h1 / v["h"]) ** e)
            if "zoomfrom" in v:   # start tight (cy0, h0), ease out to the full view by the end of the shot
                cy0, h0 = v["zoomfrom"]; e = u * u * (3 - 2 * u)
                zcy = cy0 + (v["cy"] - cy0) * e; zh = h0 * (v["h"] / h0) ** e; z = v["h"] / zh
            if b0 == DROP or b0 == (13 if VAR == "G" else 17):          # drop / return from the break: zoom punch
                dt = (n - n0) / FPS; z *= 1 + 0.12 * math.exp(-dt / 0.12)
            hh = v["h"] / z; ww = hh * W / oh
            ph = v.get("ph", 0)
            if v.get("phpath"):
                xs = PHP[v["rec"]]; i = min(max(int(round(ts[n] * 30)), 0), len(xs) - 1)
                ph = xs[i] if xs[i] is not None else ph
            cx = ph + (0.5 - v["track"]) * ww if "ph" in v else v["cx"]; cy = zcy if ("zoomfrom" in v or "zoomto" in v) else v["cy"]
            if "xmin" in v: cx = max(cx, v["xmin"] + ww / 2)
            if "wide" in v:   # hold the wide YouTube page, then ease into the sample
                tt = (n - n0) / FPS; a = min(max((tt - v.get("hold", 1.2)) / v.get("zdur", 2.3), 0), 1); a = a * a * (3 - 2 * a)
                wx, wy, wh = v["wide"]; cx = wx + (v["cx"] - wx) * a; cy = wy + (v["cy"] - wy) * a
                hh = wh * (v["h"] / wh) ** a * (1 + 0.03 * tt / 5)
            if v.get("widepanel"):   # whole playlist width, centred over a soft blurred fill (zoomed-out macro)
                x0p, y0p, x1p, y1p = v["widepanel"]; pw = W; ph_ = int(round((y1p - y0p) * W / (x1p - x0p)))
                pz = z if b0 == DROP else 1.0
                bg = cv2.resize(img[y0p:y1p, x0p + 200:x1p - 200], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                bg = cv2.GaussianBlur(bg, (0, 0), 6); bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
                bg = cv2.convertScaleAbs(bg, alpha=0.55)
                pan = cv2.resize(img[y0p:y1p, x0p:x1p], (int(pw * pz), int(ph_ * pz)), interpolation=cv2.INTER_AREA)
                ox = (W - pan.shape[1]) // 2; oy = (H - ph_) // 2 + 40 - (pan.shape[0] - ph_) // 2
                sx0, sy0 = max(0, -ox), max(0, -oy); dx0, dy0 = max(0, ox), max(0, oy)
                hcp = min(pan.shape[0] - sy0, H - dy0); wcp = min(pan.shape[1] - sx0, W - dx0)
                bg[dy0:dy0 + hcp, dx0:dx0 + wcp] = pan[sy0:sy0 + hcp, sx0:sx0 + wcp]
                outs[n] = bg
            else:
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
