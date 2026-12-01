"""Frequencies (173 BPM, Cm) — J Sewell edit, bars 21-36 (0:27.75-0:50.05), screen only, 1080x1920/30.
All 10 OBS takes are song-mode with the FL clock visible (audio tracks silent): song step = rate*t + b per run (runs.json).
Every view is smooth-follow (playhead fixed on screen), except the lead-going-in take (page mode -> ph.json).
Writes frames/ (main_/pre_/post_) for assemble.py. usage: build_freq.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 173.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
BAR0 = 21; NBARS = 16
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
    CHORD=dict(clip="02_serum_chord", cx=1100, top=137, h=900),          # playhead fixed x 974 (~32% of crop)
    LEAD=dict(clip="03_serum2", cx=1050, top=290, h=700),
    SAX=dict(clip="04_sax", cx=1290, top=200, h=640),
    MIXA=dict(clip="10_mixer", cx=735, top=140, h=1000),                  # master + strips 1-9 (moving meters)
    FILL=dict(clip="05_fill", cx=1180, top=180, h=900),
    DROP=dict(clip="08_unl", cx=522 + 282, top=60, h=1000, xmin=522),      # Serum 2 drop chords, playhead at x 524
    SHAPER=dict(clip="09_shaper", cx=925, top=200, h=900),                # logo + volume + the curve's dip
    SHAPER2=dict(clip="09_shaper", cx=1330, top=170, h=880),              # the curve dip + ramp
    LEAD06=dict(clip="06_leadin", ph="06_leadin", lead=0.40, top=148, h=860),
    DRUMS=dict(clip="07_drums", cx=1265, top=230, h=640),
    MIXB=dict(clip="10_mixer", cx=1040, top=160, h=900),
    DROP_S=dict(clip="08_unl", cx=522 + 282, top=60, h=1000, xmin=522, shift_bars=-4),   # bar 35 shown from bar 31 (same notes, full page)                  # strips with the drop meters
)
# (beat0, beat1, view, motion)
SHOTS = [
    (0, 2, "MACRO", dict(push=(1.0, 1.15), tilt=(7, 4))),        # bar 21: quick wide entry
    (2, 10, "CHORD", dict(push=(1.0, 1.06), punch=8)),            # one-chord Serum MIDI, punch on the bar-23 downbeat
    (10, 14, "LEAD", dict(push=(1.0, 1.06))),                     # Serum 2 lead hits (bar 23 b3 - bar 24 b2)
    (14, 20, "MIXA", dict(push=(1.0, 1.10), punch=16)),           # straight to the mixer (no sax), punch on bar 25
    (20, 26, "CHORD", dict(push=(1.0, 1.07), punch=24)),          # bars 26-27.5, punch on bar 27
    (26, 29, "LEAD", dict(push=(1.0, 1.05))),                     # lead hits bar 27 b3 - bar 28 b1
    (29, 32, "MACRO", dict(push=(1.1, 1.45), tilt=(-4, 0))),      # push into the drop (808 pickup)
    (32, 40, "DROP", dict(push=(1.0, 1.06), punch=36)),           # drop: Serum 2 chords (bars 29-30)
    (40, 42, "SHAPER", dict(push=(1.0, 1.05))),                   # ShaperBox volume on the PRO-800
    (42, 46, "FILL", dict(push=(1.0, 1.06))),                     # Glitch-in-the-Matrix one-shot under the playhead
    (46, 48, "DRUMS", dict(push=(1.0, 1.06))),                    # mixed drums
    (48, 52, "LEAD06", dict(push=(1.0, 1.05))),                   # lead going in, notes hitting (bar 33)
    (52, 56, "SHAPER", dict(push=(1.08, 1.0))),                   # ShaperBox again, pull out
    (56, 60, "DROP_S", dict(zoom=dict(punch=0.0, plen=9, z1=1.22, z2=1.28, exit_beats=0.0, zx=700, zy=560))),  # note zoom
    (60, 64, "MIXB", dict(zoom=dict(punch=0.0, plen=24, z1=1.12, z2=1.2, exit_beats=1.0, zx=1040, zy=610))), # meters + exit
]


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
        cx = v["cx"]
    zc = mo.get("zoom")
    if zc:
        tp = T0s + zc["punch"] * BEAT; pl = zc["plen"] / FPS; te = T1s - zc["exit_beats"] * BEAT
        if tau < tp: z = 1.0
        elif tau < tp + pl: z = 1 + (zc["z1"] - 1) * ease_out((tau - tp) / pl)
        elif tau < te or T1s <= te: z = zc["z1"] + (zc["z2"] - zc["z1"]) * (tau - tp - pl) / max(1e-6, te - tp - pl)
        else:
            ex = (tau - te) / (T1s - te) if T1s > te else 0.0; z = zc["z2"] + (5.0 - zc["z2"]) * ease_in(ex)
        a = min(1.0, (z - 1) / (zc["z1"] - 1))
        cx = cx + (zc["zx"] - cx) * a; cy = cy + (zc["zy"] - cy) * a
    hh = h / z; ww = hh * 9 / 16
    cx = min(max(cx, v.get("xmin", 0) + ww / 2), SW - ww / 2)
    cy = min(max(cy, hh / 2 + (60 if z > 1.2 else 0)), SH - 40 - hh / 2)
    return cx, cy, hh, ang, ex


def crop(img, cx, cy, hh, ang):
    s = H / hh
    M = cv2.getRotationMatrix2D((cx, cy), ang, s)
    M[0, 2] += W / 2 - cx; M[1, 2] += H / 2 - cy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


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
                acc = np.zeros((H, W, 3), np.float32)
                for u in np.linspace(0, 1, ks):
                    c = camera(shot, tau - (1 - u) * 0.5 / FPS, ts - (1 - u) * 0.5 / FPS)
                    acc += crop(img, c[0], c[1], c[2], c[3])
                out = acc / ks
            else:
                out = crop(img, c1[0], c1[1], c1[2], c1[3]).astype(np.float32)
            ex = c1[4]
            if ex > 0:
                f = out / 255; px = int(round(14 * ex))
                if px: f[..., 2] = np.roll(f[..., 2], px, 1); f[..., 0] = np.roll(f[..., 0], -px, 1)
                a = ex ** 2 * 0.9; f = f * (1 - a) + np.array([0.82, 0.93, 1.0], np.float32) * a; out = f * 255
            tag = "main" if n0 <= n < n1 else ("pre" if n < n0 else "post")
            cv2.imwrite(f"frames/{tag}_{si:02d}_{n:04d}.png", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        k += 1
    pr.kill()
    report.append((si, n0, n1, round(need[n0], 3), round(need[n1 - 1], 3)))
    print("shot", si, vn, "frames", n0, n1, "src", round(need[n0], 2), "->", round(need[n1 - 1], 2), flush=True)
json.dump(dict(shots=report, nf=NF), open("plan.json", "w"))
print("frames total", NF)
