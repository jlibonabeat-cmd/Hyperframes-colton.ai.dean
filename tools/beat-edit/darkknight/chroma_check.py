"""Per-bar chroma similarity between a recording run (bars by its clock) and the beat's 24 bars."""
import json, subprocess, numpy as np, sys
RATE = 138 / 60 * 4; BAR = 4 * 60 / 138; SR = 11025
def load(f, ss=None, to=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}", "-to", f"{to:.3f}"] if ss is not None else []) + ["-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32)
def chroma(x):
    n = 4096; f = np.fft.rfftfreq(n, 1 / SR); ok = (f > 60) & (f < 2000); pc = (np.round(12 * np.log2(f[ok] / 261.63)) % 12).astype(int)
    C = np.zeros(12)
    for i in range(0, max(1, len(x) - n), n // 2):
        S = np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n)))[ok]; np.add.at(C, pc, S)
    return C / (np.linalg.norm(C) + 1e-9)
beat = load("beat.wav"); B = [chroma(beat[int(i * BAR * SR):int((i + 1) * BAR * SR)]) for i in range(24)]
runs = json.load(open("runs.json"))
for f, rs in runs.items():
    for r in rs:
        rows = []
        for bar in range(int(np.ceil(r["s0"] / 16 + 1)), int(r["s1"] / 16 + 1)):
            t0 = ((bar - 1) * 16 - r["b"]) / RATE; x = load(f, t0, t0 + BAR)
            if len(x) < SR: continue
            c = chroma(x); sims = [float(c @ b) for b in B]
            rows.append((bar, int(np.argmax(sims)) + 1, round(max(sims), 2), round(sims[bar - 1], 2) if bar <= 24 else None))
        print(f.split("/")[-1], "t%.0f" % r["t0"], " ".join(f"{a}->{b}({c}|{d})" for a, b, c, d in rows))
