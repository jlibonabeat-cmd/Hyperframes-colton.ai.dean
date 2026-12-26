"""90s R&B chords (C# minor, 113 BPM) - chord breakdown reel, no face.
Shots (output bars, 1 bar = 2.124 s):
  A  bars 1-2   live first take (notes appear as Jack plays)            src 5.1 s
  B  bars 3-4   E# under the C# chord (pass at 2:10, fixed crop, bar 5 edit kept out)
  C  bar 5-6.5 back in key (zoomed-in pass at 5:39)
  D  bar 6.5-8 runs + E# -> E (pass at 4:41); picture switch on beat 3 of bar 6 avoids a hovered note
Audio = the recording's own audio, spliced on bar lines (bars 1-2 take, 3-4, 5-6, 7-8).
Picture leads the recording audio by ~0.07-0.13 s (measured per pass from note starts vs onsets): PIC per shot."""
import json, subprocess, numpy as np, cv2, os
SRC = "/mnt/user-data/uploads/2026-12-26_16-47-49.mp4"
BAR = 240 / 113; FPS = 30; W, H = 1080, 1920
R = 113 / 240   # bars per second
# (name, out_t0, out_t1, picture src time at out_t0, rate of src per out sec, crop top, crop h, mode, track/xfix, push)
SHOTS = [
    dict(n="A", t0=0.0,        t1=2 * BAR,    p0=5.103 + 0.0 / R,            top=220, h=600, xfix=(592 + 600 * 1080 / 1920,), push=(1.0, 1.05)),
    dict(n="B", t0=2 * BAR,    t1=4 * BAR,    p0=126.082 + 2 / 0.471,        top=185, h=650, xfix=(1015,), push=(1.0, 1.07)),
    dict(n="C", t0=4 * BAR,    t1=5.5 * BAR,  p0=330.97 + 4 / 0.4706,        top=185, h=650, track=0.4, push=(1.0, 1.06)),
    dict(n="D", t0=5.5 * BAR,  t1=9 * BAR,    p0=269.18 + 5.5 / 0.4708,      top=185, h=650, track=0.45, push=(1.0, 1.07)),
]
AUD = [(5.103 + 0.10, 2), (126.082 + 2 / 0.471 + 0.12, 2), (330.97 + 4 / 0.4706 + 0.10, 2), (269.18 + 6 / 0.4708 + 0.10, 3)]   # bars 7, 8 and the resolve into bar 1
ZOOM_IN = {"B", "D"}   # zoom-blur move into these shots (the outside note, the runs)
TOTAL = 9 * BAR; NF = int(round(TOTAL * FPS))

sc = json.load(open("scan.json")); ST = np.array([r[0] for r in sc]); SX = np.array([r[4] + 590 if r[4] >= 0 else np.nan for r in sc], float)
def ph_x(t):   # playhead x by linear fit over the local continuous piece of scan samples
    m = (ST > t - 0.9) & (ST < t + 0.9) & ~np.isnan(SX)
    ts, xs = ST[m], SX[m]
    # keep samples on the same page as the nearest one (no jumps > 60 px between neighbours)
    k = np.argmin(np.abs(ts - t)); lo = hi = k
    while lo > 0 and abs(xs[lo] - xs[lo - 1]) < 60: lo -= 1
    while hi < len(xs) - 1 and abs(xs[hi + 1] - xs[hi]) < 60: hi += 1
    ts, xs = ts[lo:hi + 1], xs[lo:hi + 1]
    if len(ts) < 2: return xs[0]
    a, b = np.polyfit(ts, xs, 1); return a * t + b

def frames_for(shot):
    n0, n1 = int(round(shot["t0"] * FPS)), int(round(shot["t1"] * FPS))
    tps = [shot["p0"] + (i / FPS - shot["t0"]) for i in range(n0, n1)]
    a = tps[0] - 0.05
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{tps[-1] - a + 0.1:.3f}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=10 ** 8)
    fi, cur = -1, None
    for i, tp in zip(range(n0, n1), tps):
        want = int(round((tp - a) * 60))
        while fi < want:
            b = p.stdout.read(1920 * 1200 * 3)
            if len(b) < 1920 * 1200 * 3: break
            cur = np.frombuffer(b, np.uint8).reshape(1200, 1920, 3); fi += 1
        yield i, tp, cur
    p.kill()

def zblur(img, z0, z1, n=8):
    acc = np.zeros(img.shape, np.float32)
    for k in range(n):
        z = z0 + (z1 - z0) * k / (n - 1)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); acc += cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return (acc / n).astype(np.uint8)

out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "out/rnb_pic.mp4"], stdin=subprocess.PIPE)
plan = []
for si, s in enumerate(SHOTS):
    w = s["h"] * W / H
    n0, n1 = int(round(s["t0"] * FPS)), int(round(s["t1"] * FPS))
    for i, tp, fr in frames_for(s):
        u = (i - n0) / max(1, n1 - n0 - 1)
        if "xfix" in s: cx = s["xfix"][0] - w / 2
        else: cx = ph_x(tp) + (0.5 - s["track"]) * w
        cx = min(max(cx, 592 + w / 2), 1905 - w / 2)
        z = s["push"][0] + (s["push"][1] - s["push"][0]) * u
        cw, chh = w / z, s["h"] / z; cy = s["top"] + s["h"] / 2
        x0, y0 = cx - cw / 2, cy - chh / 2
        M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / chh, -y0 * H / chh]])
        img = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        hl = s["n"] == "B" or (s["n"] == "D" and 7 * BAR <= i / FPS < 8 * BAR)
        if hl:
            for y0b, y1b in ((524, 552), (788, 816)):
                band = fr[y0b:y1b, 592:1905]
                bb, gg, rr = [band[:, :, c].astype(np.int16) for c in range(3)]
                mk = ((rr > 200) & (gg < 130) & (bb > 90)).astype(np.uint8)
                nl, _, st, _ = cv2.connectedComponentsWithStats(mk)
                for c in range(1, nl):
                    x, y, ww, hh = st[c, :4]
                    if ww < 12 or hh < 10: continue
                    p1 = M @ np.array([x + 592 - 3, y + y0b - 3, 1.0]); p2 = M @ np.array([x + 592 + ww + 3, y + y0b + hh + 3, 1.0])
                    cv2.rectangle(img, (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1])), (20, 20, 20), 14, cv2.LINE_AA)
                    cv2.rectangle(img, (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1])), (0, 212, 255), 8, cv2.LINE_AA)
        k_in, k_out = i - n0, n1 - 1 - i
        if s["n"] in ZOOM_IN and k_in < 3: img = zblur(img, 1.0 + 0.12 * (3 - k_in) / 3, 1.0)
        if si + 1 < len(SHOTS) and SHOTS[si + 1]["n"] in ZOOM_IN and k_out < 2: img = zblur(img, 1.0, 1.0 + 0.10 * (2 - k_out) / 2)
        out.stdin.write(img.tobytes())
        if i % 15 == 0: plan.append((i, s["n"], round(tp, 3), int(cx)))
out.stdin.close(); out.wait()
json.dump(plan, open("out/plan.json", "w"))

# audio: bar-line splices of the recording audio, 8 ms fades at each join, 0.12 s tail fade
parts = []
for k, (a0, nb) in enumerate(AUD):
    f = f"out/a{k}.wav"
    if k == 0:   # live take: metronome removed (declick.py)
        A0, sr = map(float, open("out/take_declicked.txt").read().split())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "2", "-ss", f"{a0 - A0:.4f}", "-i", "out/take_declicked.f32",
                        "-t", f"{nb * BAR:.4f}", "-af", f"afade=t=in:d=0.008,afade=t=out:st={nb * BAR - 0.008:.4f}:d=0.008", f], check=True)
        parts.append(f); continue
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a0:.4f}", "-i", SRC, "-t", f"{nb * BAR:.4f}", "-vn", "-ac", "2", "-ar", "48000",
                    "-af", f"afade=t=in:d=0.008,afade=t=out:st={nb * BAR - 0.008:.4f}:d=0.008", f], check=True)
    parts.append(f)
open("out/alist.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "out/alist.txt",
                "-af", f"afade=t=out:st={TOTAL - 0.12:.4f}:d=0.12", "out/rnb_audio.wav"], check=True)
print("frames", NF)
