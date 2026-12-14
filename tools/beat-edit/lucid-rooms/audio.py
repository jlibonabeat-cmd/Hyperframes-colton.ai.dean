"""Mix: Sample (YouTube take) -> 808 (pattern take) -> Drums (drums-only take) -> mp3 from bar 11 (chops intro + drop)."""
import json, subprocess, numpy as np
SR = 44100; BAR = 240 / 97; NB = 24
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
nseg = int(round(2 * BAR * SR))
segs = [("Sample", load("rec/01_sample.mp4", 40.0, 2 * BAR + 0.05), -15.0),
        ("808", load("rec/02_808.mp4", pic_t("02_808", S(1)) + LAG, 2 * BAR + 0.05), -13.0),
        ("Drums", load("rec/07_drumsolo.mp4", pic_t("07_drumsolo", S(18)) + LAG, 2 * BAR + 0.05), -16.5)]
out = []
for name, x, tgt in segs:
    x = fit(x, nseg); g = 10 ** ((tgt - rms(x)) / 20); x = soft(x * g)
    f = int(0.006 * SR); x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    print(name, "gain %+.1f dB -> rms %.1f peak %.1f" % (20 * np.log10(g), rms(x), 20 * np.log10(np.abs(x).max())))
    out.append(x)
nrest = int(round(NB * BAR * SR)) - 3 * nseg
m = fit(load("beat.wav", 10 * BAR, NB * BAR), nrest)
f = int(0.006 * SR); m[:f] *= np.linspace(0, 1, f)[:, None]; e = int(0.12 * SR); m[-e:] *= np.linspace(1, 0, e)[:, None]
print("mp3 part rms %.1f peak %.1f" % (rms(m), 20 * np.log10(np.abs(m).max())))
mix = np.vstack(out + [m]).astype(np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "out/mix.wav"], input=mix.tobytes())
print("mix", len(mix) / SR, "s")
