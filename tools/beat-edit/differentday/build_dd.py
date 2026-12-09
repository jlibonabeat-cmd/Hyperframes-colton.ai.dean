"""DIFFERENT DAY (140 BPM) — J Sewell edit from 0:24 (bar 15) to bar 25 (0:41.1, ~17 s, loops into the breakdown cut).
Bars 15-16 pre-drop (macro + snare roll), drop at bar 17 (0:27.4). Rolls 04-07 are smooth follow with the playhead pinned
at the grid edge (x 92); 02/03 are page views with a sweeping playhead. Face = phone reaction cam sped up 1.07x (nods at half-time).
usage: python3 build_dd.py"""
import json, os, subprocess, math, numpy as np, cv2

W, H, FPS = 1080, 1920, 30
BPM = 140.0; BAR = 4 * 60 / BPM; BEAT = BAR / 4; STEP = BAR / 16
VAR = os.environ.get("VAR", "A")
BAR0 = 17; NBARS = 10
T0 = (BAR0 - 1) * BAR
NF = int(round(NBARS * BAR * FPS))
SW, SH = 1920, 1200
RUNS = json.load(open("runs.json"))
FACE = "extra/face_cap140.mp4"   # graded cap clip (copy_A886...mov), HLG->709, sped up 1.1x
if VAR == "B": FACE = "extra/face_nocap140.mp4"   # graded no-cap clip (copy_EA853...mov), HLG->709, sped up 1.07x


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


PATH = {r: _path(r) for r in ("02", "03")}
YMID = {}
R = {f.split("/")[-1][:2]: f.split("/")[-1][:-4] for f in RUNS}

V = dict(
    MACRO=dict(clip=R["01"], cx=1050, top=110, h=1000),                                        # arrangement before the drop
    SNPRE=dict(clip=R["02"], path="02", track=0.2, xmin=95, top=300, h=480),                   # pre-drop snare roll (notes 16.62-16.75), page view
    B808F=dict(clip=R["04"], phx=92, track=0.06, xmin=91, top=370, h=620, split=True),         # face + 808 (pinned playhead at the grid edge)
    HATS=dict(clip=R["03"], path="03", track=0.3, xmin=95, top=300, h=620),                    # hi-hats (page view, rolls 19.5-20.25)
    SNARE=dict(clip=R["05"], phx=92, track=0.06, xmin=86, top=380, h=520),                     # snare pattern (roll 20.06-20.25)
    B808=dict(clip=R["04"], phx=92, track=0.06, xmin=91, top=380, h=600),                      # 808 full, dynamic zoom
    HATS4=dict(clip=R["03"], path="03", track=0.3, xmin=95, top=300, h=620, shift_bars=-4),  # hats bars 18-19.5 shown at 22-23.5 (hat band r 0.99/0.97)
    FACEFULL=dict(clip=R["01"]),
    HATSF=dict(clip=R["03"], path="03", track=0.3, xmin=95, top=300, h=620, split=True),      # face + hats
    SNAREC=dict(clip=R["05"], phx=92, track=0.06, xmin=91, top=340, h=600),                    # snare fills (rolls 20.0-20.3, 24.0-24.3), pinned playhead                                                              # full-screen face (breakdown)
    SO=dict(clip=R["08"], cx=300, top=240, h=560),                                             # Smooth Operator on the master (once)
    SNAREF=dict(clip=R["05"], phx=92, track=0.06, xmin=86, top=420, h=480, split=True),        # face + snare (roll 24.0-24.3)
)
FZ = (1.04, 1.0)
FO = dict(A=(5.03, 15.12, 8.24), B=(9.38, 12.4, 15.73), C=(3.55, 11.33, 19.33))[VAR]   # face offsets on nod bottoms: drop split, end split, breakdown full
SHOTS = [
    (0, 4.28, "B808F", dict(push=(1.0, 1.05), face=FO[0], facez=FZ)),          # 17: DROP, reaction + 808 (hits 17.0-17.75)
    (4.28, 15, "HATS", dict(push=(1.0, 1.15), tilt=(5, 2), trk=[(18.07, 0.85), (18.5, 0.85), (18.64, 0.3)])),  # 18.07-20.75: hats
    (15, 20, "B808", dict(dyn=(1.0, 1.25, 4))),                                 # 20.75-22: 808 (hits 21.0-21.75)
    (20, 26, "HATS4", dict(push=(1.0, 1.12), tilt=(-5, -2), trk=[(22.0, 0.85), (22.5, 0.85), (22.64, 0.3)])),  # 22-23.5: hats
    (26, 32, "B808F", dict(push=(1.0, 1.05), face=FO[1], facez=FZ)),            # 23.5-25: reaction + 808
    (32, 40, "FACEFULL", dict(push=(1.0, 1.06), face=FO[2])),                   # 25-27: breakdown (drums/808 out), full-screen vibing, loops
]
TR = {1: "whipH", 2: "cut", 3: "cut", 4: "cut", 5: "cut"}
if VAR == "C":   # alt cut: 808 MIDI hook, snare fills get their own shots, face over hats and 808, breakdown on face
    SHOTS = [
        (0, 4.28, "B808", dict(dyn=(1.0, 1.25, 4))),                                          # 17: DROP on the 808 MIDI (hits 17.0-17.75)
        (4.28, 11, "HATSF", dict(push=(1.0, 1.08), face=FO[0], facez=FZ, trk=[(18.07, 0.85), (18.5, 0.85), (18.64, 0.3)])),  # 18.07: face + hats
        (11, 13.5, "SNAREC", dict(push=(1.0, 1.12))),                            # 19.75: snare fill lands (20.0-20.3)
        (13.5, 20, "B808F", dict(push=(1.0, 1.05), face=FO[1], facez=FZ)),                    # 20.375: face + 808 (hits 21.0-21.75)
        (20, 27, "HATS4", dict(push=(1.0, 1.12), tilt=(-5, -2), trk=[(22.0, 0.85), (22.5, 0.85), (22.64, 0.3)])),  # 22: hats
        (27, 29.5, "SNAREC", dict(push=(1.0, 1.12))),                        # 23.6: snare fill (24.0-24.3)
        (29.5, 32, "B808", dict(dyn=(1.0, 1.2, 4))),                                          # 24.375: 808 into the breakdown
        (32, 40, "FACEFULL", dict(push=(1.0, 1.06), face=FO[2])),                             # 25-27: breakdown, full-screen vibing, loops
    ]
    TR = {1: "whipH", 2: "cut", 3: "cut", 4: "whipV", 5: "cut", 6: "cut", 7: "cut"}
VARIANT = "DD" + VAR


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
if VAR == "B": FY0 = 470; FACE_TGT = (540, 900)   # no-cap clip framing (closer shot): head, hoodie, lamp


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
