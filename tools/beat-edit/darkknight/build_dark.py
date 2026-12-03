"""Dark Knight (138 BPM, Cm) — J Sewell edits in the Let Go of U C style, one per 8-bar section:
SEC=1 bars 1-8 (0:00-0:13.9), SEC=3 bars 17-24 (0:27.8-0:41.8). 1080x1920/30.
Clock OCR runs in runs.json (song step = rate*t + b); every take used was matched against the beat's audio at the clock
position (recorded audio sits 0.10 s behind the clock; picture follows the clock). Playhead x per frame from ph_XX.json
(page sweeps and follow views); 01 pluck (recorded in the older 'finish me.flp') matches the beat only in bars 1-4.
Writes frames/ (main_/pre_/post_) + plan.json for assemble.py. usage: SEC=1 python3 build_dark.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 138.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
SEC = int(os.environ.get("SEC", "1"))
BAR0 = {1: 1, 2: 9, 3: 17}[SEC]; NBARS = 8
T0 = (BAR0 - 1) * BAR
NF = int(round(NBARS * BAR * FPS))
SW, SH = 1920, 1200
RUNS = json.load(open("runs.json"))
FACE = "/home/claude/mystery/face_graded.mp4"


def run_for(clip, step, idx=None):
    rs = sorted([r for r in RUNS[f"rec/{clip}.mp4"] if r["t1"] - r["t0"] > 5], key=lambda r: r["t0"])
    if idx is not None: return rs[idx]
    ok = [r for r in rs if r["s0"] - 1 <= step <= r["s1"] + 1]
    return max(ok or rs, key=lambda r: r["t1"] - r["t0"])


def _path(rec):
    """measured playhead x per 30 fps source frame, gaps filled from neighbours, light smoothing"""
    if not os.path.exists(f"ph_{rec}.json"): return None
    xs = np.array([np.nan if p[0] is None else p[0] for p in json.load(open(f"ph_{rec}.json"))], float)
    idx = np.nonzero(~np.isnan(xs))[0]
    if len(idx) < 2: return None
    xs = np.interp(np.arange(len(xs)), idx, xs[idx])
    # keep page flips sharp: smooth only within monotone stretches
    out = xs.copy()
    for i in range(2, len(xs) - 2):
        w = xs[i - 2:i + 3]
        if np.all(np.abs(np.diff(w)) < 60): out[i] = w.mean()
    return out


PATH = {r: _path(r) for r in ("01", "05", "06", "09")}

# views: clip, crop (cx, top, h) in source px; 'track' = measured playhead (PATH[path]) or fixed 'phx' at this fraction of the crop width
V = dict(
    PLUCK=dict(clip="01_17-11-23", path="01", phx=688, track=0.30, top=290, h=600, xmin=40),          # Serum 2 pluck MIDI (follow view, playhead x 688)
    PIGF=dict(clip="09_17-21-52", path="09", phx=1362, track=0.35, top=300, h=560),           # Pigments #3 -> #4 (follow, playhead x 1362)
    PLUCKL=dict(clip="01_17-11-23", path="01", phx=688, track=0.10, top=330, h=560),        # pluck with the playhead near the left edge: more of the coming phrase in view
    PLUCKS=dict(clip="01_17-11-23", path="01", phx=688, track=0.35, top=410, h=440, xmin=40, split=True),  # face on top + pluck roll
    PIGW2=dict(clip="09_17-21-52", path="09", phx=1362, track=0.35, top=200, h=670),          # Pigments wide, grid only (velocity lane starts ~y 875)
    DRUMSF=dict(clip="10_17-22-58", phx=800, track=0.35, top=470, h=600, split=True),        # face on top + CLICKS / perc loop clips
    SMOOTHD=dict(clip="11_17-24-56", cx=1075, top=230, h=560),                               # Smooth Operator detail: curve + live spectrum, camera travelling across
    PIG4=dict(clip="06_17-17-56", path="06", track=0.35, top=250, h=520),                    # Pigments #4 page view (playhead on screen bars 2.5-6.5)
    PIGW=dict(clip="09_17-21-52", path="09", phx=1362, track=0.35, top=130, h=740),           # Pigments wide (keys + held note + grid), for tilted handheld moves
    PIGFS=dict(clip="09_17-21-52", path="09", phx=1362, track=0.35, top=250, h=620, split=True),  # face on top + Pigments roll below
    SMOOTH=dict(clip="11_17-24-56", cx=1075, top=105, h=1025),                                # Smooth Operator full screen, zoomed out as far as the frame allows (toolbar/taskbar kept out)
    SMOOTHF=dict(clip="11_17-24-56", cx=1075, top=5, h=1006, split=True),                     # whole Smooth Operator window under the face
    DRUMS=dict(clip="10_17-22-58", phx=800, track=0.35, top=520, h=620),                      # CLICKS + Rum perc loop 130 clips, playhead x 800
    DRUMSW=dict(clip="10_17-22-58", phx=800, track=0.30, top=390, h=720),
)
FZ = (1.35, 1.1)   # face panels start zoomed in on Jack and slowly pull out (Dark Knight v3 feedback)
SHOTS_1 = [
    (0, 2, "PLUCK", dict(push=(1.0, 1.05))),                                     # pluck from bar 1: the hook
    (2, 6.6, "SMOOTHF", dict(push=(1.0, 1.16), tilt=(6, 2), face=16.6, facez=FZ)),  # face (slow zoom out) + Smooth Operator (tilted zoom in); 2.0 s, was 2.6 s
    (6.6, 8, "PIGW", dict(push=(1.0, 1.08), tilt=(-6, -3))),                     # Pigments wide, tilted handheld push, next note sliding in (bar 3)
    (8, 11, "PLUCK", dict(push=(1.0, 1.05))),                                    # pluck's second phrase, first note on the cut (bar 3)
    (11, 16, "PIGF", dict(punch=12, push=(1.0, 1.06))),                          # Pigments #4 high notes from bar 4 (punch on the note)
    (16, 23.5, "SMOOTH", dict(pan=(880, 1265), push=(1.0, 1.06), tilt=(-4, -1))),  # Smooth Operator full screen: tilted travel across the curve
    (23.5, 28, "PIGFS", dict(push=(1.0, 1.06), face=20.0, facez=FZ)),            # face (slow zoom out) + Pigments, long note enters on the cut (bar 6.9)
    (28, 32, "PIGF", dict(punch=28, push=(1.0, 1.06))),                          # Pigments high notes (bar 8) full screen, clean loop cut
]
TR_1 = {1: "zoom", 2: "whipH", 3: "cut", 4: "whipV", 5: "zoom", 6: "cut", 7: "cut"}
SHOTS_3 = [
    (0, 4, "DRUMSW", dict(push=(1.0, 1.06), tilt=(7, 4))),                       # wide tilted arrangement: CLICKS + Rum perc loop 130
    (4, 7, "SMOOTHF", dict(push=(1.0, 1.16), tilt=(6, 2), face=18.2, facez=FZ)),  # face (slow zoom out) + Smooth Operator (tilted zoom in); 1.3 s
    (7, 12, "DRUMS", dict(push=(1.0, 1.08))),                                    # CLICKS + perc loop, playhead riding the clips
    (12, 16, "PIGF", dict(punch=12, push=(1.0, 1.06))),                          # Pigments #4 high notes (bar 20), first note on the cut
    (16, 23.5, "SMOOTH", dict(pan=(1265, 880), push=(1.0, 1.06), tilt=(4, 1))),  # Smooth Operator full screen (no return to the drum loops)
    (23.5, 28, "PIGFS", dict(push=(1.0, 1.06), face=22.6, facez=FZ)),            # face (slow zoom out) + Pigments, long note enters on the cut (bar 22.9)
    (28, 32, "PIGF", dict(punch=28, push=(1.0, 1.06))),                          # Pigments high notes (bar 24) full screen, clean loop cut
]
TR_3 = {1: "whipH", 2: "cut", 3: "whipV", 4: "zoom", 5: "cut", 6: "cut"}
# variant B (Dec 3): face-first hook, fewer cuts, long Pigments holds that push in on the notes
SHOTS_1B = [
    (0, 2.4, "PLUCKS", dict(push=(1.0, 1.05), face=16.6, facez=FZ)),            # hook: face (zoom out) over the pluck's first phrase
    (2.4, 6.4, "SMOOTH", dict(pan=(880, 1265), push=(1.0, 1.06), tilt=(-4, -1))),  # Smooth Operator full screen through the bar-2 drop-out
    (6.4, 8, "PIGW", dict(push=(1.0, 1.08), tilt=(6, 3))),                        # Pigments wide, tilted, next note sliding in
    (8, 11, "PLUCK", dict(push=(1.0, 1.05))),                                     # pluck's second phrase on the cut (bar 3)
    (11, 16, "PIGF", dict(punch=12, push=(1.0, 1.08))),                           # Pigments notes (bars 3.75-5), punch on the first
    (16, 22.4, "SMOOTHD", dict(pan=(760, 1390), push=(1.0, 1.1), tilt=(5, 1))),   # J Sewell plugin macro: tight on the spectrum, camera travelling across
    (22.4, 28, "PIGW2", dict(push=(1.0, 1.15), tilt=(-6, -1))),                   # tilted handheld push as the melody comes back
    (28, 32, "PIGFS", dict(push=(1.0, 1.06), face=21.0, facez=FZ)),  # end on the face (zoom out) over the bar-8 high notes, loops
]
TR_1B = {1: "whipH", 2: "zoom", 3: "cut", 4: "whipV", 5: "zoom", 6: "whipH", 7: "cut"}
SHOTS_3B = [
    (0, 4, "DRUMSF", dict(push=(1.0, 1.06), face=18.2, facez=FZ)),               # hook: face (zoom out) over the CLICKS + perc loop clips
    (4, 6.4, "SMOOTH", dict(pan=(880, 1265), push=(1.0, 1.06), tilt=(-4, -1))),   # Smooth Operator full screen through the melody's rest
    (6.4, 12, "PIGW", dict(push=(1.0, 1.1), tilt=(6, 2))),                       # Pigments wide, tilted handheld push (bars 18.6-20)
    (12, 16, "PIGF", dict(punch=12, push=(1.0, 1.06))),                           # Pigments high notes (bar 20), punch on the first
    (16, 19.5, "SMOOTHF", dict(push=(1.0, 1.16), tilt=(-6, -2), face=22.6, facez=FZ)),  # face (zoom out) + Smooth Operator (melody on one low note)
    (19.5, 22.4, "DRUMSW", dict(push=(1.0, 1.08), tilt=(7, 3))),                  # wide tilted perc clips through the bar-22 gap
    (22.4, 28, "PIGW2", dict(push=(1.0, 1.15), tilt=(-6, -1))),                   # tilted handheld push as the melody comes back
    (28, 32, "PIGFS", dict(push=(1.0, 1.06), face=15.0, facez=FZ)),               # end on the face (zoom out) over the bar-24 high notes, loops
]
TR_3B = {1: "whipH", 2: "zoom", 3: "cut", 4: "whipV", 5: "zoom", 6: "whipH", 7: "cut"}
VAR = os.environ.get("VAR", "A")
SHOTS = {1: SHOTS_1, 3: SHOTS_3, 11: SHOTS_1B, 13: SHOTS_3B}[SEC + (10 if VAR == "B" else 0)]; TR = {1: TR_1, 3: TR_3, 11: TR_1B, 13: TR_3B}[SEC + (10 if VAR == "B" else 0)]; VARIANT = f"S{SEC}"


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
    cx = v.get("cx", 960)
    if "pan" in mo: cx = mo["pan"][0] + (mo["pan"][1] - mo["pan"][0]) * (u * u * (3 - 2 * u))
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
        if "ztrack" in zc: cy = cy + (_ztrack(zc["ztrack"], BAR0 + tau / BAR) - cy) * a
    hh = h / z; ww = hh * (W / (H - v.get('fh', FH)) if v.get('split') else 9 / 16)
    if "track" in v:
        pth = PATH.get(v.get("path"))
        phx = v.get("phx", 960)
        if pth is not None: phx = pth[min(max(int(round(src_t * 30)), 0), len(pth) - 1)]
        cx = phx + (0.5 - v["track"]) * ww
    cx = min(max(cx, v.get("xmin", 0) + ww / 2), SW - ww / 2)
    cy = min(max(cy, hh / 2 + (60 if z > 1.2 else 0)), SH - 40 - hh / 2) if not v.get('split') else cy
    return cx, cy, hh, ang, ex


PH_ = 1120; FH = 800   # split: DAW panel height, face panel height
FY0, FREG = 230, 1000   # face source region read per split shot (panel at z=1 is y 330..1130)
FACE_TGT = (470, 630)   # zoom target in the face source: his head + shoulders


def face_frame(reg, fh, zz, u):
    """face panel with a slow zoom: zz=(z_start, z_end) eased over the shot; zoom centres on FACE_TGT, z=1 is the old framing"""
    z = zz[0] + (zz[1] - zz[0]) * (u * u * (3 - 2 * u))
    base = (540.0, 330 + fh / 2.0); a = min(max((z - 1.0) / 0.35, 0.0), 1.0)
    cx = base[0] + (FACE_TGT[0] - base[0]) * a; cy = base[1] + (FACE_TGT[1] - base[1]) * a - FY0
    w, h = 1080 / z, fh / z
    x0 = min(max(cx - w / 2, 0), 1080 - w); y0 = min(max(cy - h / 2, 0), FREG - h)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(reg, M, (1080, fh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def crop(img, cx, cy, hh, ang, oh=H):
    s = oh / hh
    M = cv2.getRotationMatrix2D((cx, cy), ang, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += oh / 2 - cy
    return cv2.warpAffine(img, M, (W, oh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def src_time(clip, tau, shift_bars=0, idx=None):
    step = (T0 + tau) / STEP + shift_bars * 16
    r = run_for(clip, step, idx)
    return (step - r["b"]) / r["rate"]


os.makedirs("frames", exist_ok=True)
report = []
for si, shot in enumerate(SHOTS):
    b0, b1, vn, mo = shot; clip = V[vn]["clip"]
    n0 = int(math.ceil(b0 * BEAT * FPS - 1e-6)); n1 = min(NF, int(math.ceil(b1 * BEAT * FPS - 1e-6)))
    na, nb = max(0, n0 - 5), min(NF, n1 + 5)
    need = {n: src_time(clip, n / FPS, V[vn].get("shift_bars", 0), V[vn].get("run")) for n in range(na, nb)}
    tmin = max(0.0, min(need.values()) - 0.05); tmax = max(need.values()) + 0.05
    want = {}
    for n, ts in need.items():
        want.setdefault(int(round((ts - tmin) * 60)), []).append(n)
    split = V[vn].get("split"); fh = V[vn].get("fh", FH); OH = (H - fh) if split else H
    faces = None
    if split:
        f0 = mo["face"]; nfr = nb - na
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{f0 - (n0 - na) / FPS:.3f}", "-i", FACE,
                              "-frames:v", str(nfr), "-vf", f"crop=1080:{FREG}:0:{FY0}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        faces = np.frombuffer(raw, np.uint8).reshape(-1, FREG, W, 3)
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
            mv = max(abs(c1[2] - c0[2]) * (H / c1[2]) * 1.5, abs(c1[1] - c0[1]) * (H / c1[2]) * 1.2)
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
                fi = face_frame(faces[min(n - na, len(faces) - 1)], fh, mo.get("facez", (1.0, 1.0)), min(max((n - n0) / max(1, n1 - n0 - 1), 0), 1)).astype(np.float32)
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
json.dump(dict(shots=report, nf=NF, tr={str(k): v for k, v in TR.items()}, variant=VARIANT), open("plan.json", "w"))
print("frames total", NF)
