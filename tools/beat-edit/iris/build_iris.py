"""IRIS (A minor, 132 BPM) — J Sewell edits, every shot >= 2 s (Jack 2026-12-14), macro/plugins sparingly, face only in splits.
VAR=A: bars 9-17 (the drop, 14.5 s).  VAR=B: bars 17-25 (no bass, 14.5 s).  VAR=C: bars 17-33 (29.1 s).
Element takes cover bars 9-17 only; per Jack's arrangement screenshot the same clips repeat (chords/pluck 17-25 = 9-17,
Serum 2 #2 bass + vocal clips 25-33 = 9-17), so later bars reuse them with whole-bar shifts. Synth bass take (04): he
edits note lengths at bars 10.3 / 12.4 / 14.43 -> only bars >= 14.45 are used. Face = graded cap clip, HLG->709, 1.05x.
usage: VAR=A python3 build_iris.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 132.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
VAR = os.environ.get("VAR", "A")
BAR0 = 9 if VAR == "A" else 17; NBARS = 16 if VAR == "C" else 8
T0 = (BAR0 - 1) * BAR
NF = int(round(NBARS * BAR * FPS))
SW, SH = 1920, 1200
RUNS = json.load(open("runs.json"))
FACE = "extra/face_cap132.mp4"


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


PATH = {r: _path(r) for r in ("02", "03", "04")}
YMID = {}
R = {f.split("/")[-1][:2]: f.split("/")[-1][:-4] for f in RUNS}
S8 = 0 if VAR == "A" else -8

V = dict(
    PLUCKF=dict(clip=R["03"], path="03", track=0.35, xmin=590, top=280, h=560, split=True, shift_bars=S8),   # face + Serum pluck roll
    PLUCK=dict(clip=R["03"], path="03", track=0.35, xmin=590, top=260, h=620, shift_bars=S8),                 # Serum pluck roll
    CHORDSF=dict(clip=R["02"], path="02", track=0.35, xmin=590, top=300, h=500, split=True, shift_bars=S8),  # face + Pigments chords roll
    CHORDS=dict(clip=R["02"], path="02", track=0.35, xmin=590, top=270, h=600, shift_bars=S8),                # Pigments chords roll
    VOX=dict(clip=R["05"], phx=1024, track=0.3, top=380, h=560, shift_bars=S8),                               # vocal sample clips on the playlist
    VOXF=dict(clip=R["05"], phx=1024, track=0.3, top=300, h=330, split=True, shift_bars=-16),   # vocal track only (chords are out at 25-33)
    VFX1F=dict(clip=R["06"], cx=1100, top=255, h=680, split=True, shift_bars=-14),                           # face + ShaperBox Reverb tab (src 15-19)                 # face + vocal clips (bars 25+)
    VFX1=dict(clip=R["06"], cx=1000, top=250, h=800, shift_bars=-14 if VAR == "C" else -1, smax=14.65),   # Filter tab = bars 12.5-14.7                     # ShaperBox Filter on the vocals
    VFX2=dict(clip=R["07"], cx=1240, top=160, h=780, shift_bars=-16 if VAR == "C" else -10),   # Time tab = bars 11.25-13.1                                          # ShaperBox Drive/Time/Width on the vocals
    BASSF=dict(clip=R["04"], path="04", track=0.5, xmin=590, top=360, h=420, split=True, shift_bars=-16 if VAR == "C" else 0),  # face + synth bass (final pattern, >= 14.45)
    VFX2F=dict(clip=R["07"], cx=1240, top=200, h=640, split=True, shift_bars=-20),                            # face + ShaperBox Drive on the vocals (bars 31-33)
    MACRO2=dict(clip=R["01"], phx=1015, track=0.35, top=500, h=500),                                         # arrangement framed on the vocal + bass tracks (bars 25+)
    MACRO=dict(clip=R["01"], phx=1015, track=0.35, top=290, h=720),                                           # arrangement (once)
    FACEFULL=dict(clip=R["01"]),
)
FZ = (1.04, 1.0)
if VAR == "A":   # bars 9-17
    SHOTS = [
        (0, 6, "PLUCKF", dict(push=(1.0, 1.05), face=5.27, facez=FZ)),            # 9: DROP, face + the pluck MIDI
        (6, 12, "CHORDS", dict(dyn=(1.0, 1.2, 4), tilt=(-5, -2))),                # 10.5: Pigments chords
        (12, 18, "VOX", dict(push=(1.0, 1.06), tilt=(5, 2))),                     # 12: vocal sample clips (new clip at 13)
        (18, 24, "VFX1", dict(pan=(820, 1500), push=(1.0, 1.05), tilt=(-5, -2))), # 13.5: ShaperBox filter on the vocals
        (24, 32, "CHORDSF", dict(push=(1.0, 1.05), face=15.84, facez=FZ)),        # 15-17: face + chords, loops
    ]
    TR = {1: "cut", 2: "cut", 3: "whipH", 4: "cut"}
elif VAR == "B":   # bars 17-25 (bass out)
    SHOTS = [
        (0, 6, "CHORDSF", dict(push=(1.0, 1.05), face=3.71, facez=FZ)),           # 17: face + chords
        (6, 12, "PLUCK", dict(dyn=(1.0, 1.2, 4), tilt=(5, 2))),                   # 18.5: pluck
        (12, 18, "MACRO", dict(push=(1.0, 1.06), tilt=(6, 2))),                   # 20: the arrangement (once)
        (18, 24, "VFX2", dict(pan=(1000, 1500), push=(1.0, 1.05), tilt=(-5, -2))),# 21.5: ShaperBox on the vocals
        (24, 32, "PLUCKF", dict(push=(1.0, 1.05), face=17.52, facez=FZ)),         # 23-25: face + pluck, loops
    ]
    TR = {1: "cut", 2: "whipH", 3: "cut", 4: "cut"}
else:   # bars 17-33
    SHOTS = [
        (0, 6, "CHORDSF", dict(push=(1.0, 1.05), face=3.71, facez=FZ)),           # 17: face + chords
        (6, 12, "PLUCK", dict(dyn=(1.0, 1.2, 4), tilt=(5, 2))),                   # 18.5: pluck
        (12, 18, "VOX", dict(push=(1.0, 1.06), tilt=(-5, -2))),                   # 20: vocal sample clips
        (18, 24, "PLUCKF", dict(push=(1.0, 1.05), face=8.03, facez=FZ)),          # 21.5: face + pluck
        (24, 32, "CHORDS", dict(dyn=(1.0, 1.2, 4), tilt=(-5, -2))),               # 23-25: chords (last bars before they drop out)
        (32, 42, "VOXF", dict(push=(1.0, 1.05), face=12.22, facez=FZ)),           # 25-27.5: bass back in, face + vocal clips
        (42, 48, "VFX2", dict(pan=(1000, 1500), push=(1.0, 1.05), tilt=(5, 2))),  # 27.5-29: ShaperBox Time tab on the vocals (src 11.5-13)
        (48, 64, "VFX1F", dict(pan=(930, 1450), push=(1.0, 1.05), face=16.63, facez=FZ)),  # 29-33: face + ShaperBox Reverb on the vocals (src 15-19), loops
    ]
    TR = {1: "cut", 2: "cut", 3: "whipH", 4: "cut", 5: "cut", 6: "cut", 7: "zoom", 8: "cut"}
VARIANT = "IRIS" + VAR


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
FY0 = 500; FACE_TGT = (790, 880)   # cap clip framing: cap, guitar, shoulders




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
    if vn == "FACEFULL":   # full-screen face (breakdown), slow push, no colour change
        n0 = int(math.ceil(b0 * BEAT * FPS - 1e-6)); n1 = min(NF, int(math.ceil(b1 * BEAT * FPS - 1e-6))); na = max(0, n0 - 5); nb = min(NF, n1 + 5)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{mo['face'] - (n0 - na) / FPS:.3f}", "-i", FACE, "-frames:v", str(nb - na),
                              "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        z0, z1 = mo.get("push", (1.0, 1.06)); cx, cy = mo.get("ctr", (540, 900))
        for n in range(na, nb):
            u = min(max((n - n0) / max(1, n1 - n0 - 1), 0), 1); z = z0 + (z1 - z0) * (u * u * (3 - 2 * u))
            M = np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]])
            out = cv2.warpAffine(np.ascontiguousarray(fr[min(n - na, len(fr) - 1)]), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            tag = "main" if n0 <= n < n1 else ("pre" if n < n0 else "post")
            cv2.imwrite(f"frames/{tag}_{si:02d}_{n:04d}.png", out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        report.append((si, n0, n1, mo["face"], mo["face"])); print("shot", si, vn, "frames", n0, n1, flush=True)
        continue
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
