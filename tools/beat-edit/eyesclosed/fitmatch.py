"""Fit FL-clock playback runs (song step = RATE*t + b) and check each run's recorded audio against the beat:
corr at the clock position (best lag in +-0.4 s) and the best position anywhere in the beat (to catch pattern mode)."""
import json, subprocess, numpy as np
RATE = 127 / 60 * 4; SR = 8000; HOP = 80
def load(f, ss=None, to=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.3f}", "-to", f"{to:.3f}"] if ss is not None else []) + ["-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32)
def env(x):
    n = 400; w = np.hanning(n); f = np.fft.rfftfreq(n, 1 / SR); m = (f > 30) & (f < 4000)
    e = np.array([np.abs(np.fft.rfft(x[i:i + n] * w))[m].sum() for i in range(0, len(x) - n, HOP)])
    e = np.log1p(e); d = np.maximum(np.diff(e, prepend=e[0]), 0); return d
beat = env(load("beat.mp3"))
c = json.load(open("clock.json")); runs = {}
for f, rows in c.items():
    pts = [(t, (v[0] - 1) * 16 + (v[1] - 1) + v[2] / 24) for t, v in rows if v]
    rs = []; cur = []
    for t, s in pts:
        if cur and abs((s - cur[-1][1]) - (t - cur[-1][0]) * RATE) > 0.6: rs.append(cur); cur = []
        cur.append((t, s))
    if cur: rs.append(cur)
    fit = []
    for r in rs:
        if len(r) < 15: continue
        t = np.array([x[0] for x in r]); s = np.array([x[1] for x in r])
        fit.append(dict(t0=float(t[0]), t1=float(t[-1]), rate=RATE, b=float(np.median(s - RATE * t)), s0=float(s[0]), s1=float(s[-1])))
    m = []
    for r in fit:
        if m and abs(r["b"] - m[-1]["b"]) < 0.8 and r["t0"] - m[-1]["t1"] < 1.0: m[-1]["t1"] = r["t1"]; m[-1]["s1"] = r["s1"]
        else: m.append(r)
    for r in m:
        a = env(load(f, r["t0"], r["t1"]))
        song0 = r["t0"] + r["b"] / RATE
        k0 = int(round(song0 * SR / HOP)); L = len(a)
        def corr(k):
            if k < 0 or k + L > len(beat): return -1
            x = beat[k:k + L]; return float(np.corrcoef(a, x)[0, 1])
        lags = range(-40, 41); cs = [corr(k0 + l) for l in lags]; i = int(np.argmax(cs))
        r["corr_clock"] = round(cs[i], 3); r["lag"] = round(lags[i] * HOP / SR, 3)
        allc = [corr(k) for k in range(0, len(beat) - L, 2)]; j = int(np.argmax(allc))
        r["best_song_t"] = round(j * 2 * HOP / SR, 3); r["best_corr"] = round(allc[j], 3); r["clock_song_t"] = round(song0, 3)
    runs[f] = m
    for r in m:
        print(f.split("/")[-1], "t %.1f-%.1f bars %.2f-%.2f | at clock r=%.2f lag %+.2f | best r=%.2f at song %.2f (clock says %.2f)" % (
            r["t0"], r["t1"], r["s0"] / 16 + 1, r["s1"] / 16 + 1, r["corr_clock"], r["lag"], r["best_corr"], r["best_song_t"], r["clock_song_t"]))
json.dump(runs, open("runs.json", "w"))
