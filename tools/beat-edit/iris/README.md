# IRIS (A minor, 132 BPM) — J Sewell edits, 2026-12-14

Three edits from the drop: A = bars 9–17 (14.5 s), B = bars 17–25 (14.5 s), C = bars 17–33 (29.1 s).
Face = cap clip (`face_cap132.mp4`, 1.05x, HLG→709 tone-map, his grade untouched), only ever in a split.

Rules applied (PREFERENCES 2026-12-14): every shot ≥ 2 s; macro/plugin shots sparing; face only in splits; every shot shows what's heard.

## Pipeline
```
VAR=A python3 build_iris.py      # frames/  (A/B/C)
python3 assemble.py              # out/base.mp4 (beat.mp3, plan.json)
python3 fin_impact.py out/base.mp4 out/impA.mp4
python3 qa_all.py out/impA.mp4 NAME1,NAME2,... X   # tiles + frozen scan
```

## What each recording shows (song bars)
- 01 MACRO 9.1–41.7: arrangement. Bars 25–33 are mostly empty tracks in a 9:16 crop → used once (B only).
- 02 Pigments chords 9–17.4, 03 Serum pluck 9–17.1: rolls, reused at −8 bars for 17–25. Chords + pluck are **out at bars 25–33** (back at 33).
- 04 Synth bass: he edits note lengths at 10.3/12.4/14.4 and the final pattern is one held note → not used.
- 05 Vocal samples (playlist): vocal track y 350–590, chords waveform below. For bars 25+ crop the vocal track only.
- 06 ShaperBox (vocal FX): mixer → Filter tab (blue saw) bars 12.5–14.7 → Reverb tab (green sine) 14.75–20.3. Windows taskbar/OBS tooltip appears at the bottom ~bar 18: keep crop bottom ≤ 940.
- 07 ShaperBox: Width (pink) 8.9–11.1, Time (green steps) 11.25–13.1, Drive (dark, thin red line, dull) 13.25+.

## Shots
- A: PLUCKF · CHORDS · VOX · VFX1 (Filter) · CHORDSF
- B: CHORDSF · PLUCK · MACRO · VFX2 (Time) · PLUCKF
- C: CHORDSF · PLUCK · VOX · PLUCKF · CHORDS · VOXF (vocal only) · VFX2 (Time) · VFX1F (Reverb, face, 7.3 s loop end)
