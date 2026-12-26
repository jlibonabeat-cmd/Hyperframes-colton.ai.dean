# 90s R&B chords (C# minor, 113 BPM): chord breakdown reel (2026-12-26)
Source: one 6-min OBS recording (2026-12-26_16-47-49.mp4) of the FL piano roll (Analog Lab V, pink theme, 1920x1200 60 fps). No face, no beat export.

Pipeline: `scan.py` (5 fps: clock crops, note mask, selection, playhead) → `ocr.py` (tesseract clock) → `seg.py` (timeline) →
`declick.py` (metronome removal from the live take) → `build_rnb.py` (picture + spliced audio) → master (+9.9 dB, 4x oversampled limiter,
−14.2 LUFS / −1.2 dBTP) → `captions_rnb.py`.

Key moments in the recording:
- 0:05–0:22 live first take (record mode, notes appear as he plays; the metronome is on → declicked).
- 0:50–2:17 bars 1–4 reworked; 2:10–2:17 bars 3–4 final but he drags the bar-5 bass at the same time (keep bar 5 out of the crop).
- 2:18–3:30 bars 6–8 built (runs); 3:28–4:13 and 4:54–5:18 everything selected (pale notes) — avoid; 3:43–3:58 file dialogs.
- 4:40–4:54 clean bars 6.3 → 8 → 1–2 (zoomed-out view); 5:39–5:43 bar 5–6 zoomed in (hovered note turns green from 5:42.9).
Harmony (from the roll): bars 1–2 F#m7 (C# E F# A), bar 3 C# major add9 over E# (F) — E# is outside C# minor; bars 5–6 A maj (in key);
bar 7 B; bar 8 C# with E# then E (E# drops to E) → loops into F#m7.

Reel (17.0 s, 8 bars, loops 8 → 1): take bars 1–2 → bars 3–4 (zoom-in) → bars 5–6.5 → bars 6.5–8 runs (zoom-in).
Recording audio lags its picture ~70–130 ms (measured per pass from note starts vs onsets) → PIC per shot.

## v2 "break the scale" (problem → why → fix, Jack: "bridge marketing")
- 9 bars (19.1 s): take bars 1–2 → bars 3–4 → 5–6.5 → 6.5–8 → bar 1 resolve (the 4:40 pass runs 7 → 8 → 1 continuously, so the resolve is on screen).
- Captions: "Your 90s R&B chords sound too perfect?" → "You're stuck inside the scale" → "Break out of it: C# minor → C# major" →
  "That E# (FL calls it F) isn't in C# minor" → "E# sits a half step below F#" → "so your ear wants it to rise" → "here's the E# again..." → "...F#m7 lands. Resolved."
- Yellow outline on the F (E#) notes in bars 3–4 and bar 8 (rows 524–552 / 788–816 in the zoomed-out layout).
- v1 (plain breakdown) kept as build_rnb_v1.py / captions_rnb_v1.py.

## v3 captions (save/share copy, Jack: "F♭ is what I wanted displayed", "text blocked the notes at ~2 s")
- Copy: "Your 90s R&B chords sound too perfect?" → "You're stuck in the scale" → "The fix: one note outside the key" → "This F♭ isn't in C♯ minor"
  → "That clash = tension" → "your ear wants it to move..." → "here's the F♭ again..." → "...F♯m7 lands. Resolved. / Save this for your next session".
  (Jack's call: the boxed note is labelled F♭ on screen; FL labels it F / E#. Interval claims removed so nothing else is wrong.)
- Real ♯/♭ glyphs (DejaVu Sans Bold, stroked, Inter has none).
- Auto placement: each caption goes to the first of y=150/300/1180/1290 with no note pixels under it during its time
  (bar 2 of the take → y=1180, because the B5 note sits at the top).
