"""v8.1 mix. Built straight from the sources with each part's level-match gain applied to the whole part
(no gain steps at the joins) and a splice at every join: the incoming part starts on its bar line with a 3 ms
fade-in, the outgoing part rings on under it and fades out (equal-power), so no clicks or hard cuts.
Song bar 20 now leads into the bar-21 break, so the cut into the break is the beat's own transition.
Pre-drop: a half-beat dip (-9 dB) instead of near-silence. Then two-pass loudnorm to -14 LUFS at 48 kHz."""
import json, subprocess, re, numpy as np
SR = 44100; BAR = 240 / 97; BEAT = BAR / 4; LAG = 0.09; YT0 = 39.0
RUNS = json.load(open("runs.json"))
S = lambda bar: (bar - 1) * 16
def pic_t(rec, step):
    r = sorted(RUNS[f"rec/{rec}.mp4"], key=lambda r: r["t0"])[0]; return (step - r["b"]) / r["rate"]
def load(f, ss, dur):
    b = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{ss:.4f}", "-t", f"{dur:.4f}", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
idx = lambda b: int(round(b * BAR * SR))
def lufs(seg):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                         input=seg.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", out[out.rfind("Summary:"):]).group(1))
TAIL = 0.15
# (slot start, slot end, source, source start s, tail fade-out s, level group)
P = [(0, 2.5, "rec/01_sample.mp4", YT0, 0.030, "sample"),
     (2.5, 3.5, "rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 0.030, "808"),
     (3.5, 5, "rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 0.030, "drums"),
     (5, 11, "beat.wav", 10 * BAR, 0.030, "beat"),          # song 11-16 (chops, drop)
     (11, 18.5, "beat.wav", 19 * BAR, 0.080, "beat"),       # song 20-27.5: bar 20 -> break (21) -> drums back (22)
     (18.5, 19, "rec/01_sample.mp4", YT0 - 0.5 * BAR, 0.0, "sample")]
segs = [load(f, ss, (b1 - b0) * BAR + TAIL) for b0, b1, f, ss, _, _ in P]
ref = lufs(np.vstack([segs[3][idx(2):idx(6)], segs[4][idx(2):idx(7.5)]]))   # final beat after the drop
gain = {"beat": 0.0}
for (b0, b1, f, ss, _, grp), s in zip(P, segs):
    if grp not in gain:
        body = s[:idx(b1 - b0)]
        if grp == "sample": body = s[:idx(2.5)]
        if grp == "beat": continue
        gain[grp] = ref - lufs(body)
print({k: round(v, 1) for k, v in gain.items()})
N = idx(19); x = np.zeros((N + idx(1), 2), np.float32)
fin = int(0.003 * SR)
for i, ((b0, b1, f, ss, tf, grp), s) in enumerate(zip(P, segs)):
    s = s * 10 ** (gain[grp] / 20); n = idx(b1) - idx(b0); t = int(tf * SR)
    s = s[:n + t].copy()
    if i > 0: s[:fin] *= np.linspace(0, 1, fin)[:, None]                        # no click on the way in
    if t: s[n:n + t] *= np.cos(np.linspace(0, np.pi / 2, len(s[n:n + t])))[:, None]   # outgoing rings under the next part
    x[idx(b0):idx(b0) + len(s)] += s
x = x[:N]
gc = ref - lufs(x[idx(5):idx(6.75)]); print("chops gain %+.1f dB" % gc)   # chops lift, eased back to 0 dB inside the pre-drop breath
i0, i1, i2 = idx(5), int((7 * BAR - 0.5 * BEAT) * SR), idx(7)
x[i0:i1] *= 10 ** (gc / 20); x[i1:i2] *= np.linspace(10 ** (gc / 20), 1, i2 - i1)[:, None]
def dip(t0, t1, floor, down, up=0.004):
    i0, i1 = int(t0 * SR), int(t1 * SR); d, u = int(down * SR), int(up * SR); env = np.full(i1 - i0, floor, np.float32)
    env[:d] = np.linspace(1, floor, d); env[-u:] = np.linspace(floor, 1, u); x[i0:i1] *= env[:, None]
dip(7 * BAR - 0.5 * BEAT, 7 * BAR, 10 ** (-9 / 20), 0.060)      # half-beat breath before the drop
dip(13 * BAR - 0.28, 13 * BAR, 0.03, 0.040)                       # short gap before the drums return
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "out/mixG_lev.wav"], input=x.tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "out/mixG_lev.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True).stderr.decode()
j = json.loads(m[m.rfind("{"):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/mixG_lev.wav", "-af", af, "-ar", "48000", "out/mixG.wav"], check=True)
y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", "out/mixG.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).reshape(-1, 2)
for name, a, b in [("sample", 0, 2.5), ("808", 2.5, 3.5), ("drums", 3.5, 5), ("chops", 5, 6.75), ("drop", 7, 11), ("bar20", 11, 12), ("break", 12, 12.9), ("return", 13, 18.5), ("end", 18.5, 19)]:
    print(f"{name:7s} {lufs(y[idx(a):idx(b)]) if b - a >= 0.5 else 0:6.1f} LUFS")
