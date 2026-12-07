# In Waves (Synth X Vocal Sample) — 131 BPM, G minor

Edit A: bars 1-8 (0:00-0:14.66, loops), 6 shots, every cut on a musical change (calmer pacing, Dec 2026).

| beats | view | why the cut lands here |
|---|---|---|
| 0-6.5 | Serum 2 pad chords roll (rec 01, follow, tilt 6->2 + push) | hook: the pad |
| 6.5-13 | Pigments bass roll (rec 03, C#5 -> G#4, tilt -5->-2) | bass moves to G# (bar 2.6) |
| 13-17 | face (1.35->1.1) + Serum 'PAD - Flowers After Dark' panning logo -> preset name | chord change bar 4.25; soft promo |
| 17-21 | vocal chop clips on the playlist (rec 05) | phrase 2 |
| 21-26.5 | Pigments 'YE*' bass preset play view, pan keys -> macros | chord change bar 6.25, vocal drops out 6.5-7 |
| 26.5-32 | face + ShaperBox 3 volume curve on the chops (rec 07) | end on face, clean loop |

Sync: clock OCR -> runs.json; full-mix takes r 0.92-0.99 per bar, soloed takes match at the usual -0.1 s in their own band.
Avoid in rec 03: the C#5 is drawn at t 5.3 s (bar ~2.4). Rec 05 vocal gaps at bars 2.5-3.0 and 6.5-7.0.
Pipeline: build_waves.py -> assemble.py -> mystery/scripts/fin_impact.py; tools (fitmatch, phnotes, qa_all, sheets) as in ../deepwater.

Edit B (`VAR=B python3 build_waves.py`): the footage A left out.
| beats | view | cut on |
|---|---|---|
| 0-6.5 | Serum 2 window full screen, travel logo -> preset name -> filters | hook |
| 6.5-13 | Pigments synth page of the bass preset (rec 06, before the page switch at bar 4.39) | bass to G# |
| 13-17 | face + ShaperBox filter page (rec 07 filter page = bars 3.43-6.98) | chord change |
| 17-24 | Serum pad chords roll, bars 5.25-7 | phrase 2 |
| 24-28 | vocal chop clips, the clip re-entering at bar 7 | vocal back in |
| 28-32 | face + Pigments YE* (particles -> macros) | last bar, loop |
Rec 04 (bass follow) is a smooth-follow roll pinned at the grid's left edge (x~92) scrolling ~1364 px/bar: too fast for a calm edit, unused.
