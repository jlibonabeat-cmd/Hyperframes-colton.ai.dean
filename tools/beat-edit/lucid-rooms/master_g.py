"""v8 mix: level-match the solo stages to the final beat, near-silent gaps before the drop and the drums' return,
keep the break at its master-export level, then two-pass loudnorm to -14 LUFS / <= -1 dBTP. No fades at the loop seam."""
import subprocess, json, re, numpy as np
SR = 44100; BAR = 240 / 97; BEAT = BAR / 4
x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", "out/mixG_raw.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).reshape(-1, 2).copy()
idx = lambda b: int(round(b * BAR * SR))
def lufs(seg):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                         input=seg.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", out[out.rfind("Summary:"):]).group(1))
final = np.vstack([x[idx(7):idx(12)], x[idx(13):idx(18.5)]]); ref = lufs(final)
sample_g = ref - lufs(x[idx(0):idx(2.5)])
for name, a, b, g in [("sample", 0, 2.5, sample_g), ("808", 2.5, 3.5, None), ("drums", 3.5, 5, None), ("chops", 5, 6.75, None), ("end sample", 18.5, 19, sample_g)]:
    if g is None: g = ref - lufs(x[idx(a):idx(b)])
    x[idx(a):idx(b)] *= 10 ** (g / 20); print(f"{name:10s} gain {g:+.1f} dB")
def gap(t0, t1, floor=0.03):   # near-silence with 15 ms ramps
    i0, i1 = int(t0 * SR), int(t1 * SR); r = int(0.015 * SR); env = np.full(i1 - i0, floor, np.float32)
    env[:r] = np.linspace(1, floor, r); x[i0:i1] *= env[:, None]
gap(6.75 * BAR, 7 * BAR)                  # one beat before the drop
gap(13 * BAR - 0.28, 13 * BAR)            # ~0.3 s before the drums return
f = int(0.004 * SR)
for b in (2.5, 3.5, 5, 18.5):             # declick the source joins (not the loop seam)
    i = idx(b); x[i - f:i] *= np.linspace(1, 0.4, f)[:, None]; x[i:i + f] *= np.linspace(0.4, 1, f)[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "out/mixG_lev.wav"], input=x.tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "out/mixG_lev.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True).stderr.decode()
j = json.loads(m[m.rfind("{"):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/mixG_lev.wav", "-af", af, "-ar", "48000", "out/mixG.wav"], check=True)
y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", "out/mixG.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).reshape(-1, 2)
for name, a, b in [("sample", 0, 2.5), ("808", 2.5, 3.5), ("drums", 3.5, 5), ("chops", 5, 6.75), ("drop", 7, 12), ("break", 12, 12.9), ("return", 13, 18.5), ("end", 18.5, 19)]:
    seg = y[idx(a):idx(b)]; print(f"after {name:7s} {lufs(seg) if b - a >= 0.5 else 0:6.1f} LUFS")
for name, t0, t1 in [("pre-drop gap", 6.78 * BAR, 6.98 * BAR), ("pre-return gap", 13 * BAR - 0.25, 13 * BAR - 0.02)]:
    s = y[int(t0 * SR):int(t1 * SR)]; print(name, "rms %.1f dBFS" % (20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9)))
