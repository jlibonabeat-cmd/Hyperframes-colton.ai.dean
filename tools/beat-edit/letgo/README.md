# Let Go of U (146 BPM, Dm) — J Sewell edit, Dec 2 2026 (A, then B after feedback)

Window: from 0:13, "when the main chords stop" = bars 9–16 = 0:13.15–0:26.30 (13.15 s, an 8-bar loop, under the 15 s max).

## Takes (all song-mode, FL clock visible, 1920x1200/60)
`runs.json` is the clock OCR (`song step = rate*t + b`). Every take's own audio was matched against the beat at the
clock position (r 0.86–0.96). The recorded audio lags the clock by a constant 150–170 ms, so sync goes by the clock.

| file | label | used |
|---|---|---|
| 01_macro | macro | wide tilted opener (bars 9–10.5); Vocal Chop 20 clip entering at bar 13 |
| 02_pigments | melody 2: MIDI, then preset shown | run 0 MIDI (bars 10.5–11.1, exit zoom bars 16–17); run 1 GUI 'Indistinct*' (bars 14.1–14.75) |
| 03_pluck | Serum 2 pluck MIDI | bars 11.75–12.75 (pattern ends at bar 13: cut before the page end) |
| 04_pluckin | pluck going in | not used (note entry, not playback) |
| 05_bass | bass one shot Scanner: putting in, then follow | run 1 follow only (bars 14.75–15.25) |
| 06_smooth | Smooth Operator (master) | face split, bars 15.25–16 |
| 07_comp | MJUCjr | Klangheim VU, bars 11.1–11.75 |
| 08_shaper | ShaperBox 3 on Vocal Chop 20 | Pitch tab, bars 13.6–14.1 (he clicks Time → Pitch → Filter → Time; tab shown bar 13.14–14.17) |

All rolls and the macro are follow views: playhead fixed at x 1021 (rolls) / x 898 (macro). On this theme the
playhead is dark teal (R≈0): `(R<12)&(G+B>50)`. Notes: `(G>170)&(G-R>50)&(B>100)&(B<230)`.

## Shot plan B (beats from bar 9)
0–3 MACRO tilt · 3–6 Serum pluck MIDI from its first note · 6–8.5 Pigments MIDI (first note on the cut) · 8.5–11 MJUCjr VU · 11–15 pluck MIDI (first hit on the cut) ·
15–18.5 vocal chop on the macro (enters at beat 16) · 18.5–20.5 ShaperBox pitch curve · 20.5–23 Pigments GUI, camera travels
logo/preset → keys (melody back at beat 22) · 23–25 bass follow (note change on bar 15) · 25–28 face + Smooth Operator ·
28–32 Pigments MIDI zoom (leans 40% toward the note at the playhead, `ztrack`) + exit rush. FX: warm burn on the vocal entry, flash + streak on the exit.

## Lessons from the build
- The melody holds one F#5 for ~1.5 beats at bar 11 and the bass sustains long notes: a roll sitting on one held note
  reads as a frozen frame. Cut to a plugin there (MJUCjr), and keep bass shots around note changes.
- Face + melody-roll split didn't work here: with the velocity lane kept out, this melody (y 500–780) lands in the
  caption zone of the lower panel, and 1.5 beats of lookahead needs a wide crop.
- Plugin tabs: check which tab is showing per frame (colour scan) and cut inside one tab, never across his click.

## Run
`python3 build_letgo.py && python3 assemble.py && python3 ../fin_impact.py out/base.mp4 out/imp.mp4 &&
python3 ../fx_overlays.py out/imp.mp4 out/LET_GO_OF_U_A.mp4 fx.json`.
Face: `/home/claude/mystery/face_graded.mp4` at 20.0 s (beige hoodie, an earlier session).

## Variant C (`VARIANT=C python3 build_letgo.py`, fx `fx_c.json`)
Longer holds, face earlier, ends on the face with a clean bar-line cut (loops) instead of the exit rush:
0–3 macro · 3–6 pluck MIDI (first note) · 6–11 face + Pigments preset as the melody enters · 11–13 pluck hits · 13–15 MJUCjr ·
15–18 vocal chop on the macro · 18–20.5 ShaperBox Pitch · 20.5–22 quick macro, opposite tilt · 22–25 melody MIDI back on the cut
(punch) · 25–29 Pigments preset, camera keys → preset name · 29–32 face + Smooth Operator.
Left out: ShaperBox Time tab (the left-side framing is a flat line and dark), melody bars 11.1–11.75 / 12.4–12.75 / 15.4–16 (held notes).

## Feedback on A (Dec 2)
- 0:00–0:01: loved the macro as the Serum pluck comes in → B cuts to the pluck MIDI on its first note (bar 9 b3).
- 0:11–0:13: the exit zoom was wrong (zoomed past the high note, near-empty grid with the note at the top edge) → B
  keeps the whole melody range in view and leans toward the note at the playhead (note rows measured per 1/8 bar).
