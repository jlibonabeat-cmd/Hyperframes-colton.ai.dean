"""D mix: song bar 17 (1 bar flash-forward) then song 9-24 (16 bars). Splice at the join: incoming 3 ms fade-in on its
bar line, outgoing rings 30 ms under it (equal-power). 2 ms in/out at the loop ends. Master level untouched."""
import subprocess, numpy as np
SR = 48000; BAR = 240 / 146
def load(ss, dur):
    b = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{ss:.5f}", "-t", f"{dur:.5f}", "-i", "beat.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(b, np.float32).reshape(-1, 2).copy()
idx = lambda b: int(round(b * BAR * SR))
N = idx(17); x = np.zeros((N + SR, 2), np.float32)
a = load(16 * BAR, BAR + 0.05); n = idx(1); t = int(0.03 * SR)
a = a[:n + t]; a[n:] *= np.cos(np.linspace(0, np.pi / 2, len(a) - n))[:, None]; x[:len(a)] += a
b = load(8 * BAR, 16 * BAR + 0.01)[:idx(16)]; f = int(0.003 * SR); b[:f] *= np.linspace(0, 1, f)[:, None]
x[n:n + len(b)] += b; x = x[:N]
r = int(0.002 * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "out/mix_D.wav"], input=x.tobytes(), check=True)
print("mix", N / SR, "s")
