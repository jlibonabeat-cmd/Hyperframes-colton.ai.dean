"""Mix: Sample (YouTube take) -> 808 (pattern take) -> Drums (drums-only take) -> mp3 from bar 11 (chops intro + drop)."""
import json, subprocess, numpy as np
import os
VAR = os.environ.get("VAR", "A")
SR = 44100; BAR = 240 / 97; NB = {"A": 24, "B": 27, "C": 30, "D": 30, "F": 19, "G": 19}[VAR]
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
elif VAR == "G":   # v8: levels and gaps set in master_g.py; no fades at the loop seam
    YT0 = 39.0
    def raw(x, n): return fit(x, n)
    parts = [raw(load("rec/01_sample.mp4", YT0, 2.5 * BAR + 0.05), N(2.5)),
             raw(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, BAR + 0.05), N(1)),
             raw(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 1.5 * BAR + 0.05), N(1.5)),
             raw(load("beat.wav", 10 * BAR, 7 * BAR + 0.05), N(7)),       # song 11-17 (chops, drop)
             raw(load("beat.wav", 20 * BAR, BAR + 0.05), N(1)),           # song 21: sample alone
             raw(load("beat.wav", 21 * BAR, 5.5 * BAR + 0.05), N(5.5)),   # song 22-27.5
             raw(load("rec/01_sample.mp4", YT0 - 0.5 * BAR, 0.5 * BAR + 0.05), N(0.5))]
    tot = sum(len(p) for p in parts); parts[-1] = parts[-1][:len(parts[-1]) - (tot - N(19))] if tot > N(19) else parts[-1]
elif VAR == "F":   # v7: sections level-matched later in master_f.py
    parts = [prep(load("rec/01_sample.mp4", 38.6, 2 * BAR + 0.05), N(2), -15.0),
             prep(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, BAR + 0.05), N(1), -13.0),
             prep(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), N(2), -16.5),
             prep(load("beat.wav", 10 * BAR, 14 * BAR + 0.05), N(19) - N(5), fin=False)]   # song 11-24: chops, the drop, to bar 24
elif VAR == "D" and os.environ.get("BEAT9"):
    NB = 22
    parts = [prep(load("rec/01_sample.mp4", 38.6, 2 * BAR + 0.05), N(2), -15.0),
             prep(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 2 * BAR + 0.05), N(2), -13.0),
             prep(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), N(2), -16.5),
             prep(load("beat.wav", 8 * BAR, 4 * BAR + 0.05), N(4)),
             prep(load("beat.wav", 8 * BAR, 12 * BAR + 0.05), N(22) - N(10), fin=False)]      # full beat from bar 9 to 20
elif VAR in ("C", "D"):
    parts = [prep(load("rec/01_sample.mp4", 38.6, 2 * BAR + 0.05), N(2), -15.0),
             prep(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 2 * BAR + 0.05), N(2), -13.0),
             prep(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), N(2), -16.5),
             prep(load("beat.wav", 8 * BAR, 4 * BAR + 0.05), N(4)),                          # chops: song bars 9-12
             prep(load("beat.wav", 0.0, 20 * BAR + 0.05), N(30) - N(10), fin=False)]      # the whole beat, bar 1 to 20
else:
    parts = [prep(load("rec/01_sample.mp4", 40.0, BAR + 0.05), N(1), -15.0),
             prep(load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 2 * BAR + 0.05), N(2), -13.0),
             prep(load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), N(2), -16.5),
             prep(load("beat.wav", 8 * BAR, 2 * BAR + 0.05), N(2)),                          # chops: song bars 9-10
             prep(load("beat.wav", 0.0, 20 * BAR + 0.05), N(27) - N(7), fin=False)]       # the whole beat from bar 1 to bar 20
mix = np.vstack(parts).astype(np.float32); e = int(0.12 * SR)
if VAR != "G": mix[-e:] *= np.linspace(1, 0, e)[:, None]
OUT = {"A": "out/mix.wav", "B": "out/mixB.wav", "C": "out/mixC.wav", "D": "out/mixD9.wav" if os.environ.get("BEAT9") else "out/mixD.wav", "F": "out/mixF_raw.wav", "G": "out/mixG_raw.wav"}[VAR]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", OUT], input=mix.tobytes())
print("mix", len(mix) / SR, "s")
