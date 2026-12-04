"""Deep In The Water (153 BPM, Fm) — J Sewell edits, two 8-bar parts (12.55 s each, clean loops):
SEC=1 bars 1-8 (0:00-0:12.55), SEC=2 bars 9-16 (0:12.55-0:25.10); VAR=B = alternative cut of part 1.
Clock OCR runs in runs.json; every take matches the mp3 at the clock position (per-bar spectral r 0.94-0.99,
recorded audio 0.15 s behind the clock). Bass (Serum 2 #2) and Pigments chord notes are identical in bars 9-16 and 1-8
(picture IoU 0.98-1.0), so the bass page view (06, bars 1-9 only) is reused in part 2 with shift_bars=-8.
Playlist views (01 macro, 05 flute) follow with the playhead pinned at x 836. Smooth Operator window moves at bar 13.85.
usage: SEC=1|2 [VAR=B] python3 build_deep.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 153.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
SEC = int(os.environ.get("SEC", "1")); VAR = os.environ.get("VAR", "A")
BAR0 = {1: 1, 2: 9}[SEC]; NBARS = 8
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
    if not os.path.exists(f"ph_{rec}.json"): return None
    xs = np.array([np.nan if p[0] is None else p[0] for p in json.load(open(f"ph_{rec}.json"))], float)
    idx = np.nonzero(~np.isnan(xs))[0]
    if len(idx) < 2: return None
    xs = np.interp(np.arange(len(xs)), idx, xs[idx]); out = xs.copy()
    for i in range(2, len(xs) - 2):
        w = xs[i - 2:i + 3]
        if np.all(np.abs(np.diff(w)) < 60): out[i] = w.mean()
    return out


PATH = {r: _path(r) for r in ("06",)}
SB = -8 if SEC == 2 else 0   # bass page view only covers bars 1-9

V = dict(
    MACRO=dict(clip="01_12-44-51", phx=836, track=0.14, top=170, h=940),                       # whole arrangement: Pigments, Serum 2, flutes, Pattern 14 accent, bass
    MACROZ=dict(clip="01_12-44-51", phx=836, track=0.12, top=330, h=620),                      # Serum 2 (track 2) + accent / flute (track 4), playhead riding
    MACROZF=dict(clip="01_12-44-51", phx=836, track=0.10, top=340, h=480, split=True),         # face on top + Serum 2 / accent tracks
    FLUTEZ=dict(clip="05_12-48-58", phx=836, track=0.14, top=390, h=740),                      # flute clips zoomed: '#2 Wet Flute Diamonds' arrives bar 2.38
    PIG=dict(clip="02_12-46-32", phx=1018, track=0.35, top=360, h=520),                        # Pigments chords (follow), changes at bars 4, 5, 8 (+8)
    PIGW=dict(clip="02_12-46-32", phx=1018, track=0.30, top=250, h=700),                       # Pigments wider, for tilted handheld pushes
    BASS=dict(clip="06_12-49-32", path="06", track=0.40, top=300, h=520, shift_bars=SB),       # bass page view, playhead sweeping F3 -> D#3 -> C3
    BASSF=dict(clip="06_12-49-32", path="06", track=0.40, top=380, h=380, split=True, shift_bars=SB),  # face on top + bass page
    SMOOTH=dict(clip="07_12-50-25", cx=1052, top=105, h=1025),                                 # Smooth Operator full screen (pan across)
    SMOOTHF=dict(clip="07_12-50-25", cx=1052, top=5, h=1000, split=True),                      # whole Smooth Operator window under the face
)
FZ = (1.35, 1.1)
SHOTS_1 = [
    (0, 5, "MACRO", dict(push=(1.0, 1.06), tilt=(7, 4))),                          # wide tilted arrangement: everything from bar 1
    (5, 8, "FLUTEZ", dict(push=(1.0, 1.08), tilt=(-5, -2))),                       # flute 'Diamonds' clip arrives on the playhead (bar 2.38)
    (8, 12, "SMOOTHF", dict(push=(1.0, 1.16), tilt=(6, 2), face=16.6, facez=FZ)),   # face (zoom out) + Smooth Operator (tilted zoom in)
    (12, 15, "PIG", dict(push=(1.0, 1.12), tilt=(-4, -1))),                         # Pigments chord change on the cut (bar 4), tilted push
    (15, 18, "BASS", dict(push=(1.0, 1.06))),                                       # bass page: playhead into the C3 (bar 5)
    (18, 22, "MACROZ", dict(push=(1.0, 1.08), tilt=(5, 2))),                        # Serum 2 line + flute fading out, Pattern 14 accent coming in
    (22, 26, "SMOOTH", dict(pan=(850, 1250), push=(1.0, 1.06), tilt=(-4, -1))),    # Smooth Operator full screen: tilted travel across the curve
    (26, 29, "PIG", dict(punch=28, push=(1.0, 1.1), tilt=(4, 1))),                  # Pigments chord change (bar 8), tilted push + punch on it
    (29, 32, "BASSF", dict(push=(1.0, 1.05), face=20.0, facez=FZ)),                # end on the face (zoom out) over the bass, loops
]
TR_1 = {1: "whipH", 2: "zoom", 3: "cut", 4: "whipV", 5: "zoom", 6: "whipH", 7: "cut", 8: "zoom"}
SHOTS_2 = [
    (0, 4, "MACRO", dict(push=(1.0, 1.06), tilt=(-7, -4))),                        # wide tilted arrangement: Pattern 14 accent + Serum 2 + chords + bass
    (4, 8, "SMOOTH", dict(pan=(1250, 850), push=(1.0, 1.06), tilt=(4, 1))),       # Smooth Operator full screen (window still in place until bar 13.85)
    (8, 12, "MACROZ", dict(push=(1.0, 1.08), tilt=(5, 2))),                        # Serum 2 + accent lines riding the playhead
    (12, 15, "PIG", dict(push=(1.0, 1.12), tilt=(-4, -1))),                         # Pigments chord change on the cut (bar 12), tilted push
    (15, 19, "BASS", dict(push=(1.0, 1.06))),                                       # bass page: playhead into the C3 (bar 13)
    (19, 23, "MACROZF", dict(push=(1.0, 1.06), face=18.2, facez=FZ)),               # face (zoom out) over Serum 2 + accent
    (23, 28.5, "PIGW", dict(push=(1.0, 1.15), tilt=(-6, -1))),                     # Pigments wide, tilted handheld push into the bar-16 chord change
    (28.5, 32, "BASSF", dict(push=(1.0, 1.05), face=22.6, facez=FZ)),              # end on the face (zoom out) over the bass (source after his D#3 edit at bar 7.97), loops
]
TR_2 = {1: "zoom", 2: "whipH", 3: "cut", 4: "whipV", 5: "zoom", 6: "whipH", 7: "cut"}
SHOTS_1B = [
    (0, 5, "SMOOTHF", dict(push=(1.0, 1.12), tilt=(6, 2), face=16.6, facez=FZ)),   # hook: face (zoom out) + Smooth Operator from bar 1
    (5, 8, "FLUTEZ", dict(push=(1.0, 1.1), tilt=(-5, -1))),                        # flute 'Diamonds' arrives on the playhead (bar 2.38)
    (8, 12, "MACROZ", dict(push=(1.0, 1.08), tilt=(5, 2))),                        # Serum 2 + flute tracks
    (12, 18, "PIG", dict(push=(1.0, 1.18), tilt=(-6, 0))),                          # long tilted push: two chord changes (bars 4 and 5)
    (18, 22, "MACRO", dict(push=(1.08, 1.16), tilt=(-7, -3))),                     # wide, opposite tilt: flute fades, accent comes in
    (22, 26, "SMOOTH", dict(pan=(850, 1250), push=(1.0, 1.06), tilt=(-4, -1))),   # Smooth Operator full screen (the bass only holds one C3 here)
    (26, 32, "PIGW", dict(push=(1.0, 1.25), tilt=(6, 0))),                         # one long tilted push into the bar-8 chord change, loops
]
TR_1B = {1: "whipH", 2: "zoom", 3: "whipV", 4: "zoom", 5: "whipH", 6: "zoom"}
SHOTS = {1: SHOTS_1, 2: SHOTS_2}[SEC] if VAR == "A" else SHOTS_1B
TR = {1: TR_1, 2: TR_2}[SEC] if VAR == "A" else TR_1B
VARIANT = f"D{SEC}{VAR}"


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
