"""Level-match each v7 section to the final beat, then master to -14 LUFS integrated, <= -1 dBTP."""
import subprocess, json, re, numpy as np
SR = 44100; BAR = 240 / 97
x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", "out/mixF_raw.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).reshape(-1, 2).copy()
def lufs(seg):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         input=seg.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    tail = out[out.rfind("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1)), float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
secs = [("sample", 0, 2), ("808", 2, 3), ("drums", 3, 5), ("chops", 5, 7), ("final", 7, 19)]
idx = lambda b: int(round(b * BAR * SR))
ref, _ = lufs(x[idx(7):idx(19)])
for name, a, b in secs:
    I, pk = lufs(x[idx(a):idx(b)]); g = 0.0 if name == "final" else ref - I
    x[idx(a):idx(b)] *= 10 ** (g / 20); print(f"{name:7s} {I:6.1f} LUFS  gain {g:+.1f} dB")
f = int(0.004 * SR)
for _, a, b in secs[1:]:   # tiny crossfade-free declick at each section join
    i = idx(a); x[i:i + f] *= np.linspace(0.3, 1, f)[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "out/mixF_lev.wav"], input=x.astype(np.float32).tobytes(), check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-i", "out/mixF_lev.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True).stderr.decode()
j = json.loads(m[m.rfind("{"):])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
      f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "out/mixF_lev.wav", "-af", af, "-ar", "48000", "out/mixF.wav"], check=True)
for name, a, b in secs:
    y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", "out/mixF.wav", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]), np.float32).reshape(-1, 2)
    print(f"after {name:7s} {lufs(y[idx(a):idx(b)])[0]:6.1f} LUFS")
