"""FINISH ME (rough 04122026, 147 BPM) — J Sewell edit from 0:24 (bar 15.75): pre-drop macro -> drop at bar 17 (0:26).
VAR=A: bars 15.75-25 (0:24-0:39, ~15 s).  VAR=B: bars 15.75-33 (0:24-0:52, ~28 s).
808 order (Jack): drop = IKIGAI Spinz (Pattern 7) then Crypt; Pattern 6 from bar 25 = Seraphim -> IKIGAI Spinz -> Cvlr.
Pattern 6 bars 25-32 = bars 9-16 (spectra r 0.96-1.0 except bar 15/31), so the chops + Spinz rolls recorded at 9-16 are reused (+16 bars).
usage: VAR=A python3 build_fm.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 147.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
VAR = os.environ.get("VAR", "A")
BAR0 = 25 if VAR == "C" else 15.75; NBARS = 8 if VAR == "C" else (9.25 if VAR == "A" else 17.25)
T0 = (BAR0 - 1) * BAR
NF = int(round(NBARS * BAR * FPS))
SW, SH = 1920, 1200
RUNS = json.load(open("runs.json"))
FACE = "/home/claude/mystery/face_graded.mp4"


def run_for(clip, step, idx=None):
    rs = sorted([r for r in RUNS[f"rec/{clip}.mp4"] if r["t1"] - r["t0"] > 3], key=lambda r: r["t0"])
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


PATH = {r: _path(r) for r in ("08", "09", "10", "11")}


def _ymid(rec):
    rows = json.load(open(f"ph_{rec}.json"))
    ys = np.array([np.nan if p[3] is None else (p[3] + p[4]) / 2 for p in rows], float)
    idx = np.nonzero(~np.isnan(ys))[0]
    ys = np.interp(np.arange(len(ys)), idx, ys[idx])
    k = np.ones(21) / 21; return np.convolve(np.pad(ys, 10, mode="edge"), k, mode="valid")


YMID = {r: _ymid(r) for r in ("08", "09", "10", "11")}
R = {k: v for k, v in [(f.split("/")[-1][:-4][:2], f.split("/")[-1][:-4]) for f in RUNS]}

STK_PH0 = 960
V = dict(
    MACRO=dict(clip=R["01"], phx=1496, track=0.6, top=110, h=1000),                            # arrangement, smooth-follow playhead at x 1496: drop clips coming in
    CRYPTPOLD=dict(clip=R["09"], path="09", track=0.3, xmin=95, top=315, h=440, panel=640),     # stack: 808 Crypt page, playhead sweeping (bars 17-20)
    SPINZP=dict(clip=R["10"], path="10", track=0.3, top=400, h=330, xmin=95, panel=640),     # stack: 808 IKIGAI Spinz (Pattern 7)
    SNAPSP3=dict(clip=R["04"], phx=626, track=0.9, xmin=92, top=270, h=380, panel=640),       # stack: snaps landing on the playhead
    SPINZP2=dict(clip=R["10"], path="10", track=0.3, top=360, h=420, xmin=95, panel=960),    # stack: 808 IKIGAI Spinz (Pattern 7)
    SPINZF=dict(clip=R["10"], path="10", track=0.3, xmin=95, top=330, h=520, split=True),   # face + 808 IKIGAI Spinz (Pattern 7)
    CRYPTZ=dict(clip=R["09"], path="09", track=0.22, xmin=95, top=130, h=760),  # 808 Crypt bars 19-21, dynamic zoom riding the playhead
    SPINZZ=dict(clip=R["10"], path="10", track=0.18, xmin=95, top=120, h=760, shift_bars=-4),  # Spinz bars 18.5-19.5 at 22.5-23.5 (808 band r 0.997)
    SPINZ6Z=dict(clip=R["03"], phx=626, track=0.3, xmin=95, top=240, h=600, shift_bars=-16),  # 808 IKIGAI Spinz Pattern 6 bar 10 shown at 26 (r 1.0)
    CRYPTF=dict(clip=R["09"], path="09", track=0.3, xmin=95, top=330, h=520, split=True),   # face + 808 Crypt (real, bars 17-18.5)
    CRYPTP=dict(clip=R["09"], phx=92, track=0.03, xmin=86, top=130, h=760),                 # 808 Crypt bars 22-23.75: smooth follow, playhead pinned at the grid edge (x 92)
    CVLR8=dict(clip=R["08"], path="08", track=0.3, xmin=95, top=180, h=700),                # 808 Cvlr Enhanced (Pattern 7, plays bar 20)
    SERAF=dict(clip=R["11"], path="11", track=0.25, xmin=95, top=280, h=520, split=True),   # face + 808 Seraphim
    SPZ12=dict(clip=R["12"], phx=372, track=0.25, xmin=95, top=200, h=680),                # all-808 take, IKIGAI Spinz selected (26.0-26.65)
    SPZ12S=dict(clip=R["12"], phx=372, track=0.25, xmin=95, top=200, h=680, shift_bars=-4),  # same, shown at bar 30 (808 band r 0.999 on its notes)
    CV12=dict(clip=R["12"], phx=372, track=0.2, xmin=95, top=200, h=680, smin=26.7, smax=29.9),  # all-808 take with Cvlr selected (26.65-29.96)
    SERAPHZ=dict(clip=R["11"], path="11", track=0.2, xmin=95, top=190, h=700),  # 808 Seraphim bars 25-27, dynamic zoom
    STK7=dict(clip=R["10"], stack=["FACE", "SPINZP", "SNAPSP3"]),                            # drop: face + 808 IKIGAI Spinz + snaps (Crypt bars 17-18.45 skipped: he draws a note at 18.43)
    CRYPTP2=dict(clip=R["09"], path="09", track=0.3, xmin=95, top=250, h=560, panel=960),    # stack: 808 Crypt bars 19-21, playhead sweeping
    DLOOPP=dict(clip=R["07"], phx=340, track=0.02, top=440, h=420, xmin=330, panel=960),     # stack: perc loop clip
    SNAPSP=dict(clip=R["04"], phx=626, track=0.9, xmin=0, top=250, h=420, panel=960),        # stack: snaps landing on the playhead
    STKP=dict(clip=R["07"], stack=["DLOOPP", "CRYPTP2"]),                                    # perc loop + 808 Crypt stacked
    SERAPHP=dict(clip=R["11"], path="11", track=0.45, xmin=95, top=225, h=500, panel=960),   # stack: 808 Seraphim (plays the odd bars)
    SPINZP6=dict(clip=R["03"], phx=626, track=0.3, top=280, h=420, shift_bars=-16, panel=960),  # stack: 808 IKIGAI Spinz Pattern 6 (even bars), bars 9-11 shown at 25-27
    STK6=dict(clip=R["11"], stack=["SERAPHP", "SPINZP6"]),                                   # Seraphim + Spinz trading bars
    SERAPHP3=dict(clip=R["11"], path="11", track=0.45, xmin=95, top=230, h=380, panel=640),
    CVLRP3=dict(clip=R["12"], phx=372, track=0.3, top=330, h=380, panel=640, smin=31.06, smax=32.92),
    STKEND=dict(clip=R["12"], stack=["FACE", "SERAPHP3", "CVLRP3"]),                         # face + Seraphim (bar 31) + Cvlr (bar 32)                                    # perc loop + 808 IKIGAI Spinz stacked
    DRUMLOOP=dict(clip=R["07"], phx=340, track=0.02, top=150, h=880, xmin=330),               # Perc Loop 'Ultimate Bounce' clip entering at bar 19 (playhead pinned at x 340)
    DRUMLOOPF=dict(clip=R["07"], phx=340, track=0.02, top=150, h=660, xmin=330, split=True),  # face + Vox - Love Me + the perc loop (re-enters bar 23)
    CRYPT=dict(clip=R["09"], path="09", track=0.3, xmin=95, top=250, h=620, shift_bars=-4),   # Crypt bars 18-19 (playhead visible) shown at 22-23: 25-160 Hz r 0.965-0.997                                 # 808 Crypt, auto-scroll: notes play at the grid's left edge
    SNAPSF=dict(clip=R["04"], phx=626, track=0.95, xmin=0, top=170, h=700, split=True),               # face + Snap - Splint: playhead near the right, notes land on it and trail off
    SERAPH=dict(clip=R["11"], path="11", track=0.45, xmin=95, top=150, h=730),                          # 808 Seraphim #2 (Pattern 6), bars 25-27 real
    CHOPS=dict(clip=R["02"], cx=335, xmin=132, top=150, h=720, shift_bars=-16),                # chops MIDI (Risky slices), Pattern 6 bars 11-13 shown at 27-29
    SPINZ6=dict(clip=R["03"], phx=626, track=0.3, top=240, h=600, shift_bars=-16),             # 808 IKIGAI Spinz #2 (Pattern 6) bars 13-15.1 shown at 29-31.1
    CVLRF=dict(clip=R["12"], phx=372, track=0.3, top=240, h=660, split=True, smin=31.06, smax=32.92),  # face + 808 Cvlr Enhanced (all-808 take, Cvlr shown 31.05-32.93)
)
FZ = (1.35, 1.1)
SHOTS = [
    (0, 5, "MACRO", dict(push=(1.0, 1.06), tilt=(6, 2))),                                     # pre-drop: the arrangement with the drop clips coming in
    (5, 11, "CRYPTF", dict(push=(1.0, 1.06), face=15.0, facez=FZ, trk=[(17, 0.3), (18.12, 0.3), (18.3, 0.9), (18.5, 0.9)])),  # DROP: face + 808 Crypt (playhead slides right before 18.43 so the note he draws stays off-frame)
    (11, 16, "CRYPTZ", dict(dyn=(1.0, 1.3, 4), tilt=(5, 2))),                                 # 18.5-20: 808 Crypt, zoom riding the playhead
    (16, 21, "CVLR8", dict(dyn=(1.0, 1.25, 4), tilt=(-5, -2))),                               # 19.75: Crypt stops, its grey notes are Cvlr -> cut to the Cvlr roll
    (21, 25, "SNAPSF", dict(push=(1.0, 1.05), face=16.6, facez=FZ)),                          # bar 21: the beat drops out -> face + snaps
    (25, 30, "CRYPTP", dict(dyn=(1.0, 1.25, 4))),                                # 22-23.75: 808 Crypt back in, playhead at the grid edge
    (30, 37, "DRUMLOOPF", dict(push=(1.0, 1.05), face=18.2, facez=FZ)),                       # 23.75-25: face + perc loop (bar 24 808 not recorded)
]
TR = {1: "zoom", 2: "cut", 3: "cut", 4: "cut", 5: "cut", 6: "whipH"}
if VAR == "B":
    SHOTS += [
        (37, 41, "SERAPHZ", dict(dyn=(1.0, 1.25, 4), tilt=(-5, -2))),                        # bar 25: Seraphim
        (41, 43.5, "SPZ12", dict(push=(1.0, 1.1), tilt=(5, 2))),                             # 26.0-26.62: IKIGAI Spinz (notes 26.25, 26.5)
        (43.5, 49, "SERAPHZ", dict(dyn=(1.0, 1.25, 4), tilt=(5, 2))),                        # 26.62-28: Seraphim, into its bar-27 hits
        (49, 53, "CV12", dict(dyn=(1.0, 1.25, 4), tilt=(-5, -2))),                           # bar 28: Cvlr
        (53, 57, "SERAF", dict(push=(1.0, 1.06), face=20.0, facez=FZ)),                      # bar 29: face + Seraphim
        (57, 59.5, "SPZ12S", dict(push=(1.0, 1.1), tilt=(-5, -2))),                          # 30.0-30.62: IKIGAI Spinz
        (59.5, 65, "SERAPHZ", dict(dyn=(1.0, 1.25, 4), tilt=(-5, -2))),                      # 30.62-32: Seraphim, into its bar-31 hit
        (65, 69, "CVLRF", dict(push=(1.0, 1.06), face=21.0, facez=FZ)),                      # bar 32: face + Cvlr, ends bar 33
    ]
    TR = {1: "zoom", 2: "cut", 3: "cut", 4: "cut", 5: "cut", 6: "whipH", 7: "cut", 8: "cut", 9: "cut", 10: "cut", 11: "cut", 12: "cut", 13: "cut", 14: "cut"}
if VAR == "C":   # hook cut: the 4-808 rotation (bars 25-33), reaction cam on the first hit
    SHOTS = [
        (0, 4, "SERAF", dict(push=(1.0, 1.06), face=23.66, facez=(1.04, 1.0))),                       # 25: reaction (side-eye) + Seraphim's first hits
        (4, 6.5, "SPZ12", dict(push=(1.0, 1.1), tilt=(5, 2))),                               # 26.0-26.62: IKIGAI Spinz
        (6.5, 12, "SERAPHZ", dict(dyn=(1.0, 1.25, 4), tilt=(5, 2))),                         # 26.62-28: Seraphim
        (12, 16, "CV12", dict(dyn=(1.0, 1.25, 4), tilt=(-5, -2))),                           # 28: Cvlr
        (16, 20, "SERAF", dict(push=(1.0, 1.06), face=2.44, facez=(1.04, 1.0))),                      # 29: reaction + Seraphim
        (20, 22.5, "SPZ12S", dict(push=(1.0, 1.1), tilt=(-5, -2))),                          # 30.0-30.62: IKIGAI Spinz
        (22.5, 28, "SERAPHZ", dict(dyn=(1.0, 1.25, 4), tilt=(-5, -2))),                      # 30.62-32: Seraphim
        (28, 32, "CVLRF", dict(push=(1.0, 1.06), face=12.08, facez=(1.04, 1.0))),                     # 32: reaction + Cvlr, loops to bar 25
    ]
    TR = {k: "cut" for k in range(1, 8)}
VARIANT = "FM" + VAR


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
    if "dyn" in mo:
        z0, z1, per = mo["dyn"]; q = (tau - T0s) / (per * BEAT); k = int(q); f = q - k
        sm = lambda x: x * x * (3 - 2 * x)
        if f < 0.14 and k > 0: z = z1 - (z1 - z0) * ease_out(f / 0.14)
        else: z = z0 + (z1 - z0) * sm(min(max((f - (0.14 if k > 0 else 0)) / (0.86 if k > 0 else 1.0), 0), 1))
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
    hh = h / z; ww = hh * (W / v['panel'] if v.get('panel') else (W / (H - v.get('fh', FH)) if v.get('split') else 9 / 16))
    if v.get("ytrack") and v.get("path") in YMID:
        ym = YMID[v["path"]]; yy = ym[min(max(int(round(src_t * 30)), 0), len(ym) - 1)]
        a = min(1.0, max(0.0, (z - 1) / 0.5)); cy = cy + (yy - cy) * (0.35 + 0.65 * a)
    if "track" in v:
        pth = PATH.get(v.get("path"))
        phx = v.get("phx", 960)
        if pth is not None: phx = pth[min(max(int(round(src_t * 30)), 0), len(pth) - 1)]
        trk = v["track"]
        if "trk" in mo: trk = float(np.interp(BAR0 + tau / BAR, [a for a, _ in mo["trk"]], [b for _, b in mo["trk"]]))
        cx = phx + (0.5 - trk) * ww
    cx = min(max(cx, v.get("xmin", 0) + ww / 2), SW - ww / 2)
    cy = min(max(cy, hh / 2 + (60 if z > 1.2 else 0)), SH - 40 - hh / 2) if not (v.get('split') or v.get('panel')) else cy
    return cx, cy, hh, ang, ex


PH_ = 1120; FH = 800   # split: DAW panel height, face panel height
FY0, FREG = 230, 1000   # face source region read per split shot (panel at z=1 is y 330..1130)
FACE_TGT = (470, 630)   # zoom target in the face source: his head + shoulders
if VAR == "C":   # phone reaction cam (IMG_0291, 4K portrait), sped up 1.12x so his nods sit at half-time of 147
    FACE = "extra/face_rx.mp4"; FY0 = 560; FACE_TGT = (620, 1060)


def face_frame(reg, fh, zz, u):
    """face panel with a slow zoom: zz=(z_start, z_end) eased over the shot; zoom centres on FACE_TGT, z=1 is the old framing"""
    z = zz[0] + (zz[1] - zz[0]) * (u * u * (3 - 2 * u))
    base = (540.0, FY0 + FREG / 2.0); a = min(max((z - 1.0) / 0.35, 0.0), 1.0)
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


def src_time(clip, tau, shift_bars=0, idx=None, smin=None, smax=None):
    step = (T0 + tau) / STEP + shift_bars * 16
    if smin is not None: step = max(step, (smin - 1) * 16)
    if smax is not None: step = min(step, (smax - 1) * 16)
    r = run_for(clip, step, idx)
    return (step - r["b"]) / r["rate"]


os.makedirs("frames", exist_ok=True)
STK_PH = 960   # stacked 808 panels: each 1080 x 960


def render(si, shot, vn, OH, emit):
    """read the source frames a view needs for one shot and emit(n, tag, image) per output frame (panel height OH)."""
    b0, b1, _, mo = shot; v = V[vn]; clip = v["clip"]; sh = (b0, b1, vn, mo)
    n0 = int(math.ceil(b0 * BEAT * FPS - 1e-6)); n1 = min(NF, int(math.ceil(b1 * BEAT * FPS - 1e-6)))
    na, nb = max(0, n0 - 5), min(NF, n1 + 5)
    need = {n: src_time(clip, n / FPS, v.get("shift_bars", 0), v.get("run"), v.get("smin"), v.get("smax")) for n in range(na, nb)}
    tmin = max(0.0, min(need.values()) - 0.05); tmax = max(need.values()) + 0.05
    want = {}
    for n, ts in need.items():
        want.setdefault(int(round((ts - tmin) * 60)), []).append(n)
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{tmin:.3f}", "-to", f"{tmax:.3f}", "-i", f"rec/{clip}.mp4",
                           "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    k = 0; maxk = max(want)
    while k <= maxk:
        b = pr.stdout.read(SW * SH * 3)
        if len(b) < SW * SH * 3: break
        img = np.frombuffer(b, np.uint8).reshape(SH, SW, 3)
        for n in want.get(k, []):
            tau = n / FPS; ts = need[n]
            c1 = camera(sh, tau, ts); c0 = camera(sh, tau - 0.5 / FPS, ts - 0.5 / FPS)
            mv = max(abs(c1[2] - c0[2]) * (OH / c1[2]) * 1.5, abs(c1[1] - c0[1]) * (OH / c1[2]) * 1.2)
            ks = int(min(32, mv / 4)); ks = ks if ks >= 4 else 1
            if ks > 1:
                acc = np.zeros((OH, W, 3), np.float32)
                for u in np.linspace(0, 1, ks):
                    c = camera(sh, tau - (1 - u) * 0.5 / FPS, ts - (1 - u) * 0.5 / FPS)
                    acc += crop(img, c[0], c[1], c[2], c[3], OH)
                out = acc / ks
            else:
                out = crop(img, c1[0], c1[1], c1[2], c1[3], OH).astype(np.float32)
            ex = c1[4]
            if ex > 0:
                f = out / 255; px = int(round(14 * ex))
                if px: f[..., 2] = np.roll(f[..., 2], px, 1); f[..., 0] = np.roll(f[..., 0], -px, 1)
                a = ex ** 2 * 0.9; f = f * (1 - a) + np.array([0.82, 0.93, 1.0], np.float32) * a; out = f * 255
            tag = "main" if n0 <= n < n1 else ("pre" if n < n0 else "post")
            emit(n, tag, out)
        k += 1
    pr.kill()
    return n0, n1, need


report = []
for si, shot in enumerate(SHOTS):
    b0, b1, vn, mo = shot; v = V[vn]
    if "stack" in v:
        os.makedirs("panels", exist_ok=True); PHs = H // len(v["stack"])
        n0 = int(math.ceil(b0 * BEAT * FPS - 1e-6)); n1 = min(NF, int(math.ceil(b1 * BEAT * FPS - 1e-6))); na = max(0, n0 - 5); nb = min(NF, n1 + 5)
        for p, sub in enumerate(v["stack"]):
            if sub == "FACE":
                raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{mo['face'] - (n0 - na) / FPS:.3f}", "-i", FACE,
                                      "-frames:v", str(nb - na), "-vf", f"crop=1080:{FREG}:0:{FY0}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
                fcs = np.frombuffer(raw, np.uint8).reshape(-1, FREG, W, 3)
                for n in range(na, nb):
                    tag = "main" if n0 <= n < n1 else ("pre" if n < n0 else "post")
                    fi = face_frame(fcs[min(n - na, len(fcs) - 1)], PHs, mo.get("facez", (1.0, 1.0)), min(max((n - n0) / max(1, n1 - n0 - 1), 0), 1))
                    cv2.imwrite(f"panels/{tag}_{si:02d}_{p}_{n:04d}.png", fi, [cv2.IMWRITE_PNG_COMPRESSION, 1])
            else:
                _, _, need = render(si, shot, sub, PHs, lambda n, tag, out, p=p: cv2.imwrite(f"panels/{tag}_{si:02d}_{p}_{n:04d}.png", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1]))
        import glob as _g
        for fp in sorted(_g.glob(f"panels/*_{si:02d}_0_*.png")):
            tag, _, _, n = fp.split("/")[-1][:-4].split("_")
            parts = [cv2.imread(fp.replace(f"_{si:02d}_0_", f"_{si:02d}_{p}_")) for p in range(len(v["stack"]))]
            out = np.vstack(parts)
            for p in range(1, len(parts)): out[p * PHs - 2:p * PHs + 2] = 12
            cv2.imwrite(f"frames/{tag}_{si:02d}_{n}.png", out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    else:
        split = v.get("split"); fh = v.get("fh", FH); OH = (H - fh) if split else H
        faces = None; n0 = int(math.ceil(b0 * BEAT * FPS - 1e-6)); n1 = min(NF, int(math.ceil(b1 * BEAT * FPS - 1e-6))); na = max(0, n0 - 5); nb = min(NF, n1 + 5)
        if split:
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{mo['face'] - (n0 - na) / FPS:.3f}", "-i", FACE,
                                  "-frames:v", str(nb - na), "-vf", f"crop=1080:{FREG}:0:{FY0}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
            faces = np.frombuffer(raw, np.uint8).reshape(-1, FREG, W, 3)

        def emit(n, tag, out, split=split, faces=faces, fh=fh, n0=n0, n1=n1, na=na, mo=mo):
            if split:
                fi = face_frame(faces[min(n - na, len(faces) - 1)], fh, mo.get("facez", (1.0, 1.0)), min(max((n - n0) / max(1, n1 - n0 - 1), 0), 1)).astype(np.float32)
                out = np.vstack([fi, out]); out[fh - 2:fh + 2] = 12
            cv2.imwrite(f"frames/{tag}_{si:02d}_{n:04d}.png", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
        n0, n1, need = render(si, shot, vn, OH, emit)
    report.append((si, n0, n1, round(need[n0], 3), round(need[n1 - 1], 3)))
    print("shot", si, vn, "frames", n0, n1, "src", round(need[n0], 2), "->", round(need[n1 - 1], 2), flush=True)
json.dump(dict(shots=report, nf=NF, tr={str(k): v for k, v in TR.items()}, variant=VARIANT, bar0=BAR0, bpm=BPM), open("plan.json", "w"))
print("frames total", NF)
