"""'In the dark' flute & synth sample (162 BPM, Dm) — cookup edit, bars 1-12 (0:00-0:17.78), screen only, 1080x1920/30.
Footage: one 35-min OBS take of the session (1920x1200/60). Every shot is clock-synced: FL clock OCR (fine_clock*.json ->
runs_fine.json) gives the pattern position p(t) = rate*t + b (steps) per playback run; each shot plays the pattern
position its bars have in the sample (4-bar patterns repeat every 4 bars; the Pigments #2 'Dark Bass' loop is 8 bars).
Runs at 166 BPM (before the tempo change) are retimed automatically through their own fitted rate.
Writes frames to frames/ then encodes with the sample audio. usage: build_cookup.py out.mp4"""
import json, os, subprocess, sys, math, numpy as np, cv2

OUT = sys.argv[1]
W, H, FPS = 1080, 1920, 30
BPM = 162.0; BAR = 4 * 60 / BPM; STEP = BAR / 16
NBARS = 12; DUR = NBARS * BAR
NF = int(round(DUR * FPS))
SW, SH = 1920, 1200
RUNS = json.load(open("runs_fine.json"))


def run(t0):
    return [r for r in RUNS if abs(r["t0"] - t0) < 0.15][0]


# views: how to place the camera.  ph = (bar1_x, px_per_bar) for a roll (playhead x from position), crop height h,
# crop top y, horizontal mode: follow (playhead at frac of width) or fixed cx.
CHOP = dict(ph=(545, 270), h=570, top=310, follow=0.42, xmin=545, xmax=1900)    # below the channel-rack overlay (y<375)
PIG = dict(ph=(516, 171), h=600, top=140, follow=0.42, xmin=520, xmax=1900)
GUI = dict(h=860, top=230, cx=1090)
# Pigments stab roll, fixed framing on the stab clusters (the stabs are a 2-bar copy: bar 1 beat 4 pasted to bar 3 beat 4)
PIG_PASTE = dict(h=740, top=130, cx=860)                  # 6:04-6:07: selects bar-1 cluster, pastes it to bar 3, playhead runs through
PIG_B = dict(h=700, top=150, cx=1000)                     # 6:16: the bar-3 cluster in the standard view
PIG_Z = dict(h=740, top=130, cx=700, zx=628, zy=345)      # 6:12 zoomed view: the bar-1 cluster, zoom target                                             # Dark Bass visualiser (fire) + title edge
# shots: (bar0, bar1, view, run t0, pattern position at shot start (steps), camera extras)
# v2 (Jack, Nov 30): Pigments-stab footage was out of time (its audio r~0.06 vs the sample) -> gone. Bass = the
# Pigments #2 'Dark Bass' pattern at 21:39 (audio r=0.97 vs the sample): bar 1 notes, then the bar-5 notes pasted in
# at bar 3 and played on the second bass hit (note zoom). Dark Bass GUI framed wide (readable). No prism / rainbow.
BASS1 = dict(h=440, top=420, cx=640)                                  # bar-1 C#3 notes next to the keyboard
BASS5 = dict(h=600, top=280, cx=968, zx=1075, zy=694)                # bar-5 notes: pasted at bar 3, hit at bar 5
GUIW = dict(h=960, top=160, cx=860)                                   # PIGMENTS + 'Dark Bass*' + fire + engine knobs
GUIF = dict(h=860, top=215, cx=1110, zx=1110, zy=640)                 # Dark Bass: wide on the name, slow push into the fire
GUIW = dict(h=860, top=200, cx=1110)                                  # Dark Bass close: fire + engine/filter knobs
SMOOTH = dict(h=1000, top=150, cx=960)                                # spectrum + curve + logo + mixer strips below
SHOTS = [
    (0, 1, BASS1, 1299.8, 0, dict(push=(1.0, 1.08))),                   # bass notes on the first hit (21:39)
    (1, 2, CHOP, 272.6, 16, dict(push=(1.0, 1.05))),                    # chop pattern 2-bar loop (4:33)
    (2, 3, GUIF, 1323.7, 32, dict(zoom=dict(punch=0.0, plen=40, z1=1.4, z2=1.45, exit_bars=0.0))),  # visualiser
    (3, 4, SMOOTH, 1812.5, 48, dict(push=(1.0, 1.1))),                  # master Smooth Operator + mixer, song mode (30:17)
    (4, 5, BASS5, 1299.8, 64, dict(zoom=dict(punch=0.0, plen=9, z1=1.7, z2=1.85, exit_bars=0.0))),   # bar-5 notes hit
    (5, 6, CHOP, 261.0, 0, dict(push=(1.04, 1.0))),                     # putting the chops in (4:21)
    (6, 7, CHOP, 262.5, 0, dict(push=(1.0, 1.04))),                     # next pass (4:22)
    (7, 8, GUIW, 1323.7, 112, dict(push=(1.0, 1.08))),                  # Dark Bass close-up
    (8, 12, CHOP, 275.5, 0, dict(zoom=dict(punch=2.0, plen=9, z1=1.5, z2=1.65, exit_bars=0.24))),    # final pattern, zoom + exit
]
TRANS = {1: "whipH", 2: "zoom", 3: "whipV", 4: "zoom", 5: "whipH", 6: "cut", 7: "whipV", 8: "zoom"}   # at shot index -> into it


def ease_out(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def ease_in(u): u = min(max(u, 0), 1); return u ** 2.2


def camera(shot, tau):
    """-> (cx, cy, h) of the source crop at sample time tau (center + height; width = h*9/16)."""
    b0, b1, v, rt, p0, ex = shot
    T0, T1 = b0 * BAR, b1 * BAR
    u = (tau - T0) / (T1 - T0)
    pos = p0 + (tau - T0) / STEP
    h = v["h"]
    if "push" in ex:
        z = ex["push"][0] + (ex["push"][1] - ex["push"][0]) * u
    else:
        z = 1.0
    zoomcfg = ex.get("zoom")
    exit_u = 0.0
    if zoomcfg:
        tp = T0 + zoomcfg["punch"] * BAR; te = T1 - zoomcfg["exit_bars"] * BAR; pl = zoomcfg["plen"] / FPS
        if tau < tp: z = 1.0 + 0.15 * (tau - T0) / max(1e-6, tp - T0)
        elif tau < tp + pl: z = 1.15 + (zoomcfg["z1"] - 1.15) * ease_out((tau - tp) / pl)
        elif tau < te or T1 <= te: z = zoomcfg["z1"] + (zoomcfg["z2"] - zoomcfg["z1"]) * (tau - tp - pl) / (te - tp - pl)
        else:
            exit_u = (tau - te) / (T1 - te) if T1 > te else 0.0
            z = zoomcfg["z2"] + (5.0 - zoomcfg["z2"]) * ease_in(exit_u)
    hh = h / z; ww = hh * 9 / 16
    cy = v["top"] + h / 2
    if "ph" in v:
        x0, bp = v["ph"]
        fit = PHFIT.get(id(shot))
        phx = (fit[0] * (pos % 64) + fit[1]) if fit else x0 + (pos % 64) / 16 * bp
        cx = phx + (0.5 - v["follow"]) * ww
        if zoomcfg: cy = 425 + (cy - 425) / max(z, 1)   # zoom toward the chop note rows (y ~470-750)
        cx = min(max(cx, v["xmin"] + ww / 2), v["xmax"] - ww / 2)
    else:
        cx = v["cx"]
        if zoomcfg and "zx" in v:
            a = min(1.0, (z - 1) / (zoomcfg["z1"] - 1))
            cx = cx + (v["zx"] - cx) * a; cy = cy + (v["zy"] - cy) * a
    cy = min(max(cy, hh / 2 + (150 if z > 1.3 else 100)), (875 if "ph" not in v and "zx" in v else SH - 40) - hh / 2)
    return cx, cy, hh, exit_u


PHFIT = {}


def detect_ph(img):
    f = img[400:860, 520:1900].astype(np.int16); B, G, R = f[..., 0], f[..., 1], f[..., 2]
    m = (R > 110) & (G > 100) & (B < 80) & (R - B > 50)
    col = m.sum(0)
    return float(np.argmax(col) + 520) if col.max() > 150 else None


def src_time(shot, tau):
    b0, b1, v, rt, p0, ex = shot
    r = run(rt)
    pos = p0 + (tau - b0 * BAR) / STEP
    return (pos - r["b"]) / r["rate"]


def crop(img, cx, cy, hh):
    ww = hh * 9 / 16
    sx = W / ww
    M = np.float32([[sx, 0, W / 2 - sx * cx], [0, sx, H / 2 - sx * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


os.makedirs("frames", exist_ok=True)
report = []
for si, shot in enumerate(SHOTS):
    b0, b1 = shot[0], shot[1]
    n0, n1 = int(math.ceil(b0 * BAR * FPS - 1e-6)), int(math.ceil(b1 * BAR * FPS - 1e-6))
    n1 = min(n1, NF)
    # extra frames either side for transitions (rendered from this shot's own footage)
    na, nb = max(0, n0 - 5), min(NF, n1 + 5)
    need = {}
    for n in range(na, nb):
        tau = n / FPS
        ts = src_time(shot, tau)
        need[n] = ts
    tmin, tmax = min(need.values()) - 0.05, max(need.values()) + 0.05
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tmin:.3f}", "-to", f"{tmax:.3f}", "-i", "cookup.mp4", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
    if "ph" in shot[2]:
        pts = []
        for n, ts in list(need.items())[::3]:
            k = min(max(int(round((ts - tmin) * 60)), 0), len(fr) - 1)
            x = detect_ph(fr[k]); pos = shot[4] + (n / FPS - b0 * BAR) / STEP
            if x is not None: pts.append((pos % 64, x))
        if len(pts) >= 4:
            P = np.array(pts); a, c = np.polyfit(P[:, 0], P[:, 1], 1)
            res = np.abs(P[:, 1] - (a * P[:, 0] + c)); keep = res < max(25, np.median(res) * 3)
            a, c = np.polyfit(P[keep, 0], P[keep, 1], 1)
            PHFIT[id(shot)] = (a, c)
            print(f"  shot {si}: playhead x = {a:.2f}*pos + {c:.0f} ({keep.sum()}/{len(P)} frames, {a*16:.0f} px/bar)")
    for n, ts in need.items():
        k = int(round((ts - tmin) * 60)); k = min(max(k, 0), len(fr) - 1)
        img = fr[k]
        # camera motion blur: average sub-frame camera positions when the camera moves fast
        c0 = camera(shot, n / FPS - 0.5 / FPS); c1 = camera(shot, n / FPS)
        # blur only real camera moves (zoom punches / rushes); steady playhead-follow stays sharp (no ghosting)
        mv = abs(c1[2] - c0[2]) * (W / (c1[2] * 9 / 16)) * 1.5
        ks = int(min(32, mv / 4))
        ks = ks if ks >= 6 else 1
        if ks > 1:
            acc = np.zeros((H, W, 3), np.float32)
            for u in np.linspace(0, 1, ks):
                c = camera(shot, n / FPS - (1 - u) * 0.5 / FPS)
                acc += crop(img, c[0], c[1], c[2])
            out = acc / ks
        else:
            out = crop(img, c1[0], c1[1], c1[2]).astype(np.float32)
        ex = c1[3]
        if ex > 0:                                                    # exit rush: chromatic split + warm-white flash
            f = out / 255; px = int(round(14 * ex))
            if px: f[..., 2] = np.roll(f[..., 2], px, 1); f[..., 0] = np.roll(f[..., 0], -px, 1)
            a = ex ** 2 * 0.9
            f = f * (1 - a) + np.array([0.82, 0.93, 1.0], np.float32) * a
            out = f * 255
        tag = "main" if n0 <= n < n1 else ("pre" if n < n0 else "post")
        cv2.imwrite(f"frames/{tag}_{si:02d}_{n:04d}.png", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 1])
    report.append((si, n0, n1, round(need[n0], 3), round(need[n1 - 1], 3)))
    del fr
    print("shot", si, "frames", n0, n1, "src", round(need[n0], 2), "->", round(need[n1 - 1], 2), flush=True)
json.dump(dict(shots=report, nf=NF, trans=TRANS), open("cookup_plan.json", "w"))
print("frames total", NF)
