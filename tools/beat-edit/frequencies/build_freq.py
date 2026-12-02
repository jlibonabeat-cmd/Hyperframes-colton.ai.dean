"""Frequencies (173 BPM, Cm) — J Sewell edit, bars 21-36 (0:27.75-0:50.05), screen only, 1080x1920/30.
All 10 OBS takes are song-mode with the FL clock visible (audio tracks silent): song step = rate*t + b per run (runs.json).
Every view is smooth-follow (playhead fixed on screen), except the lead-going-in take (page mode -> ph.json).
Writes frames/ (main_/pre_/post_) for assemble.py. usage: build_freq.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 173.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
BAR0 = 19; NBARS = 18
T0 = (BAR0 - 1) * BAR
NF = int(round(NBARS * BAR * FPS))
SW, SH = 1920, 1200
RUNS = json.load(open("runs.json")); PH = json.load(open("ph.json"))


def run_for(clip, step):
    rs = [r for r in RUNS[f"rec/{clip}.mp4"] if r["s0"] - 1 <= step <= r["s1"] + 1]
    if not rs:   # transition pad frames just outside a run: nearest run (extrapolated, only used in blurred pad frames)
        rs = [min(RUNS[f"rec/{clip}.mp4"], key=lambda r: min(abs(step - r["s0"]), abs(step - r["s1"])))]
    return max(rs, key=lambda r: r["t1"] - r["t0"])


# views: clip, crop (cx, top, h) in source px; 'ph' = follow measured playhead with this lead (fraction of crop width)
V = dict(
    MACRO=dict(clip="01_macro", cx=1300, top=170, h=1000),
    MACRO0=dict(clip="01_macro", cx=1300, top=170, h=1000, shift_bars=2),   # bars 19-20 filler (macro from 21-22)
    CHORD=dict(clip="02_serum_chord", track=0.25, top=137, h=900, xmin=470),          # playhead fixed x 974 (~32% of crop)
    LEAD=dict(clip="03_serum2", cx=1050, top=290, h=700),
    SAX=dict(clip="04_sax", cx=1290, top=200, h=640),
    MIXA=dict(clip="10_mixer", cx=735, top=140, h=1000),                  # master + strips 1-9 (moving meters)
    FILL=dict(clip="05_fill", cx=1180, top=180, h=900),
    DROP=dict(clip="08_unl", cx=685, top=175, h=765, xmin=470),          # keys light up at the play line (x 521); no toolbar/velocity      # Serum 2 drop chords, playhead at x 524
    SHAPER=dict(clip="09_shaper", cx=925, top=200, h=900),                # logo + volume + the curve's dip
    SHAPER2=dict(clip="09_shaper", cx=1330, top=170, h=880),              # the curve dip + ramp
    LEAD06=dict(clip="06_leadin", ph="06_leadin", lead=0.40, top=148, h=860),
    DRUMS=dict(clip="07_drums", cx=1265, top=230, h=640),
    MIXB=dict(clip="10_mixer", cx=1040, top=160, h=900),
    # split views (face on top 1080x800, DAW below 1080x1120): 'h' = source crop height for the 1080x1120 panel
    MIXF=dict(clip="10_mixer", cx=735, top=150, h=700, split=True, shift_bars=2),      # bars 19-20 filler: mixer from 21-22
    MIXF2=dict(clip="10_mixer", cx=735, top=150, h=700, split=True),                  # face + mixer (real time)
    CHORDF=dict(clip="02_serum_chord", track=0.30, top=200, h=940, xmin=470, split=True, fh=640, fy=350),  # face on top, roll below
    SAXMAC=dict(clip="01_macro", cx=1300, top=560, h=580),                              # Track 8 '#5 Wet Sax' + fade-in, playhead x 1241
    TRYP=dict(clip="01_macro", cx=1280, top=630, h=460),                               # Track 8 '9. PRO-800 - One Shot - Trypticon at Night'
    DRUMMAC=dict(clip="07_drums", cx=1245, top=180, h=760),                             # Track 10 'Drums mixed', playhead x ~1200
    MIXBF=dict(clip="10_mixer", cx=1040, top=170, h=800, split=True),                 # drop meters under the face
    DROP_S=dict(clip="08_unl", cx=685, top=175, h=765, xmin=470, shift_bars=-4),   # bar 35 shown from bar 31 (same notes, full page)                  # strips with the drop meters
)
# (beat0, beat1, view, motion)
SHOTS = [   # beats from bar 19 (v5, Dec 2)
    (0, 8, "MACRO0", dict(push=(1.0, 1.12), tilt=(7, 3))),        # bars 19-20: arrangement, held
    (8, 14, "CHORDF", dict(push=(1.0, 1.04), face=15.0)),         # bar 21: you on top, chords below
    (14, 24, "SAXMAC", dict(push=(1.0, 1.10))),                   # sax fades in (0:05) -> kalimba accent at bar 25
    (24, 34, "CHORD", dict(zoom=dict(punch=6.0, plen=9, z1=1.45, z2=1.55, exit_beats=0.0, zy=690))),  # chords, zoom on bar 27
    (34, 37, "LEAD", dict(push=(1.0, 1.05))),                     # lead hits
    (37, 40, "MACRO", dict(push=(1.1, 1.45), tilt=(-4, 0))),      # push into the drop
    (40, 46, "DROP", dict(push=(1.0, 1.05), punch=40)),           # DROP: Serum 2 chords
    (46, 50, "DRUMMAC", dict(push=(1.0, 1.06), punch=48)),        # drums in the macro
    (50, 54, "LEAD06", dict(push=(1.0, 1.05))),                   # lead notes hitting
    (54, 56, "SHAPER", dict(push=(1.0, 1.05))),                   # ShaperBox
    (56, 60, "DRUMMAC", dict(push=(1.06, 1.0), punch=56)),        # drums in the macro (bar 33)
    (60, 68, "TRYP", dict(push=(1.0, 1.10), punch=64)),           # Trypticon at Night one-shot (bar 34), playhead riding it
    (68, 72, "SHAPER", dict(zoom=dict(punch=0.0, plen=24, z1=1.12, z2=1.2, exit_beats=1.0, zx=925, zy=650))),   # ShaperBox + exit
]


def _path(clip):
    arr = PH.get(clip) or []
    xs = np.array([np.nan if (v is None or not 450 < v < 1000) else v for v in arr], float)
    idx = np.nonzero(~np.isnan(xs))[0]
    if len(idx) < 2: return None
    i0, i1 = idx[0], idx[min(3, len(idx) - 1)]
    slope = (xs[i1] - xs[i0]) / max(1, i1 - i0)
    for i in range(i0): xs[i] = max(480.0, xs[i0] - slope * (i0 - i))
    for i in range(1, len(xs)):
        if np.isnan(xs[i]): xs[i] = xs[i - 1]
    k = np.ones(7) / 7; xs = np.convolve(np.pad(xs, 3, mode="edge"), k, "valid")
    return xs


PATH = {c: _path(c) for c in ("02_serum_chord", "03_serum2")}


def ease_out(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def ease_in(u): u = min(max(u, 0), 1); return u ** 2.2


def camera(shot, tau, src_t):
    """-> cx, cy, hh, angle, exit_u"""
    b0, b1, vn, mo = shot; v = V[vn]
    T0s, T1s = b0 * BEAT, b1 * BEAT; u = (tau - T0s) / (T1s - T0s)
    z = 1.0; ang = 0.0; ex = 0.0
    if "push" in mo: z = mo["push"][0] + (mo["push"][1] - mo["push"][0]) * u
    if "punch" in mo and tau >= mo["punch"] * BEAT:
        dt = tau - mo["punch"] * BEAT
        z *= 1 + 0.10 * np.exp(-dt / 0.10) * min(1.0, dt * FPS / 2 + 0.5)
    if "tilt" in mo: ang = mo["tilt"][0] + (mo["tilt"][1] - mo["tilt"][0]) * u
    h = v["h"]; cy = v["top"] + h / 2
    if "ph" in v:
        arr = PH[v["ph"]]; k = min(max(int(round(src_t * 30)), 0), len(arr) - 1)
        xs = [arr[j] for j in range(max(0, k - 4), min(len(arr), k + 5)) if arr[j]]
        phx = float(np.median(xs)) if xs else 1000.0
        cx = phx + (0.5 - v["lead"]) * h * 9 / 16
    else:
        cx = v.get("cx", 960)
    zc = mo.get("zoom")
    if zc:
        tp = T0s + zc["punch"] * BEAT; pl = zc["plen"] / FPS; te = T1s - zc["exit_beats"] * BEAT
        if tau < tp: z = 1.0
        elif tau < tp + pl: z = 1 + (zc["z1"] - 1) * ease_out((tau - tp) / pl)
        elif tau < te or T1s <= te: z = zc["z1"] + (zc["z2"] - zc["z1"]) * (tau - tp - pl) / max(1e-6, te - tp - pl)
        else:
            ex = (tau - te) / (T1s - te) if T1s > te else 0.0; z = zc["z2"] + (5.0 - zc["z2"]) * ease_in(ex)
        a = min(1.0, (z - 1) / (zc["z1"] - 1))
        if "zx" in zc: cx = cx + (zc["zx"] - cx) * a
        if "zy" in zc: cy = cy + (zc["zy"] - cy) * a
    hh = h / z; ww = hh * (W / (H - v.get('fh', FH)) if v.get('split') else 9 / 16)
    if "track" in v:
        pth = PATH[v["clip"]]; k = min(max(int(round(src_t * 30)), 0), len(pth) - 1)
        cx = pth[k] + (0.5 - v["track"]) * ww
    cx = min(max(cx, v.get("xmin", 0) + ww / 2), SW - ww / 2)
    cy = min(max(cy, hh / 2 + (60 if z > 1.2 else 0)), SH - 40 - hh / 2)
    return cx, cy, hh, ang, ex


PH_ = 1120; FH = 800   # split: DAW panel height, face panel height


def crop(img, cx, cy, hh, ang, oh=H):
    s = oh / hh
    M = cv2.getRotationMatrix2D((cx, cy), ang, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += oh / 2 - cy
    return cv2.warpAffine(img, M, (W, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def src_time(clip, tau, shift_bars=0):
    step = (T0 + tau) / STEP + shift_bars * 16
    r = run_for(clip, step)
    return (step - r["b"]) / r["rate"]


os.makedirs("frames", exist_ok=True)
report = []
for si, shot in enumerate(SHOTS):
    b0, b1, vn, mo = shot; clip = V[vn]["clip"]
    n0 = int(math.ceil(b0 * BEAT * FPS - 1e-6)); n1 = min(NF, int(math.ceil(b1 * BEAT * FPS - 1e-6)))
    na, nb = max(0, n0 - 5), min(NF, n1 + 5)
    need = {n: src_time(clip, n / FPS, V[vn].get("shift_bars", 0)) for n in range(na, nb)}
    tmin = max(0.0, min(need.values()) - 0.05); tmax = max(need.values()) + 0.05
    want = {}
    for n, ts in need.items():
        want.setdefault(int(round((ts - tmin) * 60)), []).append(n)
    split = V[vn].get("split"); fh = V[vn].get("fh", FH); OH = (H - fh) if split else H
    faces = None
    if split:
        f0 = mo["face"]; nfr = nb - na
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f0 - (n0 - na) / FPS:.3f}", "-i", "/home/claude/mystery/face_graded.mp4",
                              "-frames:v", str(nfr), "-vf", f"crop=1080:{fh}:0:{V[vn].get('fy', 330 + (FH - fh) // 2)}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        faces = np.frombuffer(raw, np.uint8).reshape(-1, fh, W, 3)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{tmin:.3f}", "-to", f"{tmax:.3f}", "-i", f"rec/{clip}.mp4",
                           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    k = 0; last = None; maxk = max(want)
    while k <= maxk:
        b = pr.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        img = np.frombuffer(b, np.uint8).reshape(SH, SW, 3); last = img
        for n in want.get(k, []):
            tau = n / FPS; ts = need[n]
            c1 = camera(shot, tau, ts); c0 = camera(shot, tau - 0.5 / FPS, ts - 0.5 / FPS)
            mv = abs(c1[2] - c0[2]) * (H / c1[2]) * 1.5
            ks = int(min(32, mv / 4)); ks = ks if ks >= 4 else 1
            if ks > 1:
                acc = np.zeros((OH, W, 3), np.float32)
                for u in np.linspace(0, 1, ks):
                    c = camera(shot, tau - (1 - u) * 0.5 / FPS, ts - (1 - u) * 0.5 / FPS)
                    acc += crop(img, c[0], c[1], c[2], c[3], OH)
                out = acc / ks
            else:
                out = crop(img, c1[0], c1[1], c1[2], c1[3], OH).astype(np.float32)
            ex = c1[4]
            if ex > 0:
                f = out / 255; px = int(round(14 * ex))
                if px: f[..., 2] = np.roll(f[..., 2], px, 1); f[..., 0] = np.roll(f[..., 0], -px, 1)
                a = ex ** 2 * 0.9; f = f * (1 - a) + np.array([0.82, 0.93, 1.0], np.float32) * a; out = f * 255
            if split:
                fi = faces[min(n - na, len(faces) - 1)].astype(np.float32)
                if split == "bottom":
                    out = np.vstack([out, fi]); out[PH_ - 2:PH_ + 2] = 12
                else:
                    out = np.vstack([fi, out]); out[fh - 2:fh + 2] = 12
            tag = "main" if n0 <= n < n1 else ("pre" if n < n0 else "post")
            cv2.imwrite(f"frames/{tag}_{si:02d}_{n:04d}.png", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        k += 1
    pr.kill()
    report.append((si, n0, n1, round(need[n0], 3), round(need[n1 - 1], 3)))
    print("shot", si, vn, "frames", n0, n1, "src", round(need[n0], 2), "->", round(need[n1 - 1], 2), flush=True)
json.dump(dict(shots=report, nf=NF), open("plan.json", "w"))
print("frames total", NF)
