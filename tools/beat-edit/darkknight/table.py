import json, numpy as np
RATE = 138 / 60 * 4; BEAT = 60 / 138
runs = json.load(open("runs.json"))
SHIFT = {"01": 1.0}   # beats: content heard this many beats after the clock position (pluck rendered 1 beat late)
for rec in ["01", "02", "03", "05", "06", "07", "08", "09"]:
    f = [k for k in runs if k.split("/")[-1].startswith(rec)][0]; ph = json.load(open(f"ph_{rec}.json"))
    for ri, r in enumerate(runs[f]):
        if r["t1"] - r["t0"] < 4: continue
        line = []; phx = []
        for bar in range(1, 25):
            s = ""
            for bt in range(4):
                song = ((bar - 1) * 4 + bt - SHIFT.get(rec, 0)) * BEAT
                t0 = (song * RATE - r["b"]) / RATE
                if t0 < r["t0"] or t0 + BEAT > r["t1"] + 0.05: s += " "; continue
                fr = [ph[k] for k in range(int(t0 * 30), int((t0 + BEAT) * 30)) if k < len(ph)]
                hits = [x[1] for x in fr if x[1] is not None]; cnt = np.mean([x[2] for x in fr]) if fr else 0
                phx += [x[0] for x in fr if x[0]]
                if not hits: s += "?" if cnt > 30 else "."
                elif np.mean(hits) > 0.5: s += "H"
                elif cnt > 30: s += "n"
                else: s += "."
            line.append(s)
        print(f"{rec} run{ri} t{r['t0']:.0f}-{r['t1']:.0f} phx~{int(np.median(phx)) if phx else None}: " + "|".join(line))
