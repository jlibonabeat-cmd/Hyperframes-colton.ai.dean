"""v9.1 trial-reel mix (46.4 s loop): song 13 flash-forward, sample 1.75 bars, 808 2, drums 4, chops 2 (breath), final beat song 13-20 back to frame 0. Was:: song 16 (payoff first) -> sample 1 bar -> 808 half bar -> drums half bar ->
chops (song 12) with a half-beat breath -> drop song 13-15, which runs straight back into song 16 at frame 0.
Same splice rules as master_g2.py (whole-part gains, 3 ms fade-in, outgoing rings under the next part)."""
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
P = [(0, 1, "beat.wav", 12 * BAR, 0.030, "beat"),                       # song 13 (flash-forward)
     (1, 2.75, "rec/01_sample.mp4", YT0, 0.030, "sample"),
     (2.75, 4.75, "rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 0.030, "808"),
     (4.75, 8.75, "rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(17)) + LAG, 0.030, "drums"),
     (8.75, 10.75, "beat.wav", 10 * BAR, 0.030, "chops"),               # song 11-12
     (10.75, 18.75, "beat.wav", 12 * BAR, 0.0, "beat")]                 # song 13-20 -> loops into song 13
segs = [load(f, ss, (b1 - b0) * BAR + TAIL) for b0, b1, f, ss, _, _ in P]
ref = lufs(segs[5][:idx(8)])
gain = {"beat": 0.0}
for (b0, b1, f, ss, _, grp), s_ in zip(P, segs):
    if grp not in gain: gain[grp] = ref - lufs(s_[:idx(b1 - b0)])
print({k: round(v, 1) for k, v in gain.items()})
N = idx(18.75); x = np.zeros((N + idx(1), 2), np.float32); fin = int(0.003 * SR); hb = int(0.5 * BEAT * SR)
for i, ((b0, b1, f, ss, tf, grp), s_) in enumerate(zip(P, segs)):
    n = idx(b1) - idx(b0); t = int(tf * SR); s_ = s_[:n + t].copy(); g = 10 ** (gain[grp] / 20)
    env = np.full(len(s_), g, np.float32)
    if grp == "chops": env[n - hb:n] = np.linspace(g, 1, hb); env[n:] = 1     # ease the lift out inside the breath
    s_ *= env[:, None]
    if i > 0: s_[:fin] *= np.linspace(0, 1, fin)[:, None]
    if t: s_[n:n + t] *= np.cos(np.linspace(0, np.pi / 2, len(s_[n:n + t])))[:, None]
    x[idx(b0):idx(b0) + len(s_)] += s_
x = x[:N]
def dip(t0, t1, floor, down, up=0.004):
    i0, i1 = int(t0 * SR), int(t1 * SR); d, u = int(down * SR), int(up * SR); env = np.full(i1 - i0, floor, np.float32)
    env[:d] = np.linspace(1, floor, d); env[-u:] = np.linspace(floor, 1, u); x[i0:i1] *= env[:, None]
dip(10.75 * BAR - 0.5 * BEAT, 10.75 * BAR, 10 ** (-9 / 20), 0.060)
r = int(0.002 * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]   # loop seam: song 20 -> song 13 is a jump, so 2 ms in/out
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "out/mixH_lev.wav"], input=x.tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "out/mixH_lev.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True).stderr.decode()
j = json.loads(m[m.rfind("{"):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/mixH_lev.wav", "-af", af, "-ar", "48000", "out/mixH.wav"], check=True)
y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", "out/mixH.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).reshape(-1, 2)
for name, a, b in [("open", 0, 1), ("sample", 1, 2.75), ("808", 2.75, 4.75), ("drums", 4.75, 8.75), ("chops", 8.75, 10.6), ("final", 10.75, 18.75)]:
    print(f"{name:9s} {lufs(y[idx(a):idx(b)]):6.1f} LUFS")
