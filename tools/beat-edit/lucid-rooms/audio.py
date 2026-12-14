"""Mix: Sample (YouTube take) -> 808 (pattern take) -> Drums (drums-only take) -> mp3 from bar 11 (chops intro + drop)."""
import json, subprocess, numpy as np
import os
VAR = os.environ.get("VAR", "A")
SR = 44100; BAR = 240 / 97; NB = 24 if VAR == "A" else 12
RUNS = json.load(open("runs.json")); LAG = 0.09   # OBS audio trails the clock by ~0.09 s
def pic_t(rec, step):
    r = sorted(RUNS[f"rec/{rec}.mp4"], key=lambda r: r["t0"])[0]; return (step - r["b"]) / r["rate"]
def load(f, ss, dur):
    b = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{ss:.4f}", "-t", f"{dur:.4f}", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
def fit(x, n): return np.vstack([x, np.zeros((n - len(x), 2), np.float32)])[:n] if len(x) < n else x[:n]
def rms(x): return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
def soft(x, ceil=0.89): return np.tanh(x / ceil) * ceil
S = lambda bar: (bar - 1) * 16
def prep(x, n, tgt=None, fin=True):
    x = fit(x, n)
    if tgt is not None: x = soft(x * 10 ** ((tgt - rms(x)) / 20))
    f = int(0.006 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]
    if fin: x[-f:] *= np.linspace(1, 0, f)[:, None]
    print("seg %.2f s rms %.1f peak %.1f" % (n / SR, rms(x), 20 * np.log10(np.abs(x).max() + 1e-9))); return x
N = lambda bars: int(round(bars * BAR * SR))
if VAR == "A":
    parts = [prep(load("rec/01_sample.mp4", 40.0, 2 * BAR + 0.05), N(2), -15.0),
             prep(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 2 * BAR + 0.05), N(2), -13.0),
             prep(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), N(2), -16.5),
             prep(load("beat.wav", 10 * BAR, 18 * BAR + 0.05), N(24) - 3 * N(2), fin=False)]
else:
    parts = [prep(load("rec/01_sample.mp4", 40.0, BAR + 0.05), N(1), -15.0),
             prep(load("beat.wav", 10 * BAR, 2 * BAR + 0.05), N(2)),                         # chops: song bars 11-12 (intro, risers in)
             prep(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 2 * BAR + 0.05), N(2), -13.0),
             prep(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), N(2), -16.5),
             prep(load("beat.wav", 16 * BAR, 5 * BAR + 0.05), N(12) - N(7), fin=False)]       # full beat 17-20 + bar 21 (sample alone)
mix = np.vstack(parts).astype(np.float32); e = int(0.12 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None]
OUT = "out/mix.wav" if VAR == "A" else "out/mixB.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", OUT], input=mix.tobytes())
print("mix", len(mix) / SR, "s")
