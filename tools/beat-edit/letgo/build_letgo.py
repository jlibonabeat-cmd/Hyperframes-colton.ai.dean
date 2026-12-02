"""Let Go of U (146 BPM, Dm) — J Sewell edit, bars 9-16 (0:13.15-0:26.30, 13.15 s), 1080x1920/30.
All takes are song-mode with the FL clock visible: song step = rate*t + b per run (runs.json); takes' own audio checked
against the beat (r 0.86-0.96). Rolls and the macro are follow views (playhead fixed on screen: pigments/pluck/bass x 1021,
macro x 898). Two-part takes: 02_pigments run 0 = MIDI, run 1 = preset GUI; 05_bass run 0 = putting in, run 1 = follow.
Writes frames/ (main_/pre_/post_) for assemble.py. usage: build_letgo.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 146.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
BAR0 = 9; NBARS = 8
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


# views: clip, crop (cx, top, h) in source px; 'track' = playhead (fixed x 'phx') at this fraction of the crop width
V = dict(
    MACRO=dict(clip="01_macro", cx=1040, top=150, h=960),                                   # wide: tracks 2-8 + ruler, playhead x 898
    VOX=dict(clip="01_macro", phx=898, track=0.30, top=330, h=560),                          # Track 4 'Vocal Chop 20 - Closure' from bar 13
    PIG=dict(clip="02_pigments", run=0, phx=1021, track=0.40, top=415, h=470),               # melody MIDI (notes y 550-780, velocity lane from 887)
    PIGZ=dict(clip="02_pigments", run=0, phx=1021, track=0.18, top=415, h=470),
    PLUCK=dict(clip="03_pluck", phx=1021, track=0.40, top=290, h=470),                        # Serum 2 pluck MIDI (notes y 400-630)
    COMP=dict(clip="07_comp", cx=1050, top=240, h=520),                                       # MJUCjr: Klangheim logo + VU
    SHAPERT=dict(clip="08_shaper", cx=800, top=170, h=860, xmin=545),                         # same framing, Time tab (bar 15.22-17)
    SHAPER=dict(clip="08_shaper", cx=800, top=170, h=860, xmin=545),                          # ShaperBox 3 logo + Pitch step curve (tab shown bar 13.14-14.17)
    GUI=dict(clip="02_pigments", run=1, cx=760, top=160, h=700),                            # Pigments GUI full screen, camera travels logo/preset -> keys/knobs
    PIGF=dict(clip="02_pigments", run=0, phx=1021, track=0.10, top=165, h=720, split=True),   # face on top, melody MIDI below
    GUIF=dict(clip="02_pigments", run=1, cx=985, top=30, h=860, split=True),                  # Pigments 'Indistinct*' under the face
    BASS=dict(clip="05_bass", run=1, phx=1021, track=0.40, top=185, h=700),                   # bass follow-along (notes y 380-600)
    SMOOTHF=dict(clip="06_smooth", cx=990, top=0, h=960, split=True),                         # Smooth Operator whole window under the face
)
# (beat0, beat1, view, motion) — beats from bar 9
SHOTS_B = [
    (0, 3, "MACRO", dict(push=(1.0, 1.06), tilt=(7, 4))),          # wide tilted arrangement: bass comes in
    (3, 6, "PLUCK", dict(push=(1.0, 1.05))),                       # Serum 2 pluck MIDI from its first note (bar 9 b3), as Jack asked
    (6, 8.5, "PIG", dict(push=(1.0, 1.05))),                       # Pigments melody, first note on the cut (bar 10 b2)
    (8.5, 11, "COMP", dict(push=(1.0, 1.06), punch=9)),            # MJUCjr VU while the melody holds F#5 (roll would sit on one note)
    (11, 15, "PLUCK", dict(push=(1.0, 1.06))),                     # Serum 2 pluck hits (bar 11 b3 -> bar 12), first hit on the cut
    (15, 18.5, "VOX", dict(push=(1.0, 1.08))),                     # vocal chop clip slides in, enters at bar 13 (beat 16), playhead riding it; pluck pattern ends at bar 13
    (18.5, 20.5, "SHAPER", dict(push=(1.0, 1.05))),                # ShaperBox pitch curve on the vocal chop (before his tab click at bar 14.17)
    (20.5, 23, "GUI", dict(pan=(760, 1100), push=(1.0, 1.04))),    # Pigments 'Indistinct*': camera travels to the keys as the melody returns (bar 14 b2)
    (23, 25, "BASS", dict(push=(1.0, 1.05))),                      # bass notes, note change on bar 15 (cut before the long held note)
    (25, 28, "SMOOTHF", dict(face=20.0)),                          # face + Smooth Operator (static)
    (28, 32, "PIGZ", dict(zoom=dict(punch=0.0, plen=8, z1=1.1, z2=1.3, exit_beats=0.75,
                                    ztrack=[(16.0, 688), (16.125, 591), (16.5625, 666), (16.8125, 645)]))),   # zoom leans toward the note at the playhead (40%), whole melody stays in view + exit rush
]
TR_B = {1: "cut", 2: "cut", 3: "whipH", 4: "cut", 5: "whipV", 6: "zoom", 7: "whipH", 8: "whipV", 9: "cut", 10: "zoom"}

# variant C: longer holds, face + Pigments preset as the melody enters, ShaperBox Time tab, ends on the face (clean loop cut)
SHOTS_C = [
    (0, 3, "MACRO", dict(push=(1.0, 1.06), tilt=(7, 4))),          # wide tilted arrangement (opener he loved)
    (3, 6, "PLUCK", dict(push=(1.0, 1.05))),                       # Serum 2 pluck MIDI from its first note
    (6, 11, "GUIF", dict(push=(1.0, 1.05), face=16.6)),            # face on top, Pigments 'Indistinct*' as the melody enters (bar 10 b2)
    (11, 13, "PLUCK", dict(push=(1.0, 1.05))),                     # pluck hits again (bar 11 b3 -> 12 b1), first hit on the cut
    (13, 15, "COMP", dict(push=(1.0, 1.06), punch=14)),            # MJUCjr VU (melody holds a long note here)
    (15, 18, "VOX", dict(push=(1.0, 1.08))),                       # vocal chop slides in, enters at beat 16
    (18, 20.5, "SHAPER", dict(push=(1.0, 1.05))),                  # ShaperBox Pitch curve on the chop (before his tab click)
    (20.5, 22, "MACRO", dict(push=(1.12, 1.2), tilt=(-6, -3))),    # quick wide macro, opposite tilt, into the melody's return
    (22, 25, "PIG", dict(punch=22, push=(1.0, 1.05))),             # melody back on the cut (bar 14 b2), punch on the note
    (25, 29, "GUI", dict(pan=(1100, 760), push=(1.04, 1.0))),     # Pigments preset, camera travels keys -> logo/preset as the line jumps up (bar 16.1)
    (29, 32, "SMOOTHF", dict(face=20.0)),                          # end on the face + Smooth Operator, clean bar-line cut (loops)
]
TR_C = {1: "cut", 2: "zoom", 3: "cut", 4: "whipH", 5: "whipV", 6: "zoom", 7: "whipH", 8: "cut", 9: "whipH", 10: "zoom"}

VARIANT = os.environ.get("VARIANT", "B")
SHOTS = SHOTS_C if VARIANT == "C" else SHOTS_B
TR = TR_C if VARIANT == "C" else TR_B


def _ztrack(keys, bar, glide=0.07):
    """y of the note at the playhead; glides (smoothstep) into each next note over `glide` bars before it lands."""
    y = keys[0][1]
    for (b0, y0), (b1, y1) in zip(keys, keys[1:]):
        if bar >= b1: y = y1
        elif bar > b1 - glide:
            u = (bar - (b1 - glide)) / glide; y = y0 + (y1 - y0) * u * u * (3 - 2 * u)
    return y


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
        cx = v["phx"] + (0.5 - v["track"]) * ww
    cx = min(max(cx, v.get("xmin", 0) + ww / 2), SW - ww / 2)
    cy = min(max(cy, hh / 2 + (60 if z > 1.2 else 0)), SH - 40 - hh / 2) if not v.get('split') else cy
    return cx, cy, hh, ang, ex


PH_ = 1120; FH = 800   # split: DAW panel height, face panel height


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
json.dump(dict(shots=report, nf=NF, tr={str(k): v for k, v in TR.items()}, variant=VARIANT), open("plan.json", "w"))
print("frames total", NF)
