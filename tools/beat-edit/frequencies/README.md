# Frequencies (173 BPM, Cm) — J Sewell edit, Dec 1 2026

10 song-mode OBS takes (1920x1200/60, silent audio, FL clock visible) of bars 21-44. Window bars 21-36 (ambient 21-28,
808 pickup on the last 16th of bar 28, drop 29-36, 808 cuts on the bar-37 line -> loops). mp3 = FL song time (drop
onsets median -2 ms off the grid).

1. `ocr_all.py` — 10 fps clock OCR on every take -> clock.json; fit runs (step = rate*t + b) -> runs.json.
2. `phscan.py` / `phscan2.py` — per-frame playhead x (rolls: dark-teal line; playlists: their own colour). All views but
   the lead-going-in take are smooth-follow (playhead fixed), so crops are static and the page scrolls under them.
3. `density.py` — per-beat note pixels at/after the playhead for each roll -> plan cuts only where notes hit.
4. `build_freq.py` (shots = beat ranges) -> frames/; `assemble.py` (whips / zoom-blur / settle shake + beat audio) ->
   `beat-edit/fin_impact.py` -> `beat-edit/fx_overlays.py` (warm leak on the drop, flash+streak on the bar-34 cut).
Safe zone: crop each roll so its note rows span ~15-75% of the frame; a dense full-height roll can only take a ~1.25x
zoom before notes drop into the caption zone.
