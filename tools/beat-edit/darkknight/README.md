# Dark Knight (138 BPM, Cm) — J Sewell edits, Dec 2 2026

The beat is 24 bars in three 8-bar sections. Jack wants one piece per section.

- **Section 1:** `SEC=1 python3 build_dark.py && python3 assemble.py`, then `fin_impact`.
- **Section 3:** the same with `SEC=3`.
- **Section 2 (bars 9–16):** not built yet; waiting on footage.

## Sync

- `fitmatch.py` fits the FL clock OCR into runs and correlates each run's own audio with the beat at the clock position.
- `chroma_check.py` compares the harmony per bar.
- Takes in the current project, *finish me_3.flp*, match the beat with r 0.85–0.97. Their audio sits 0.10 s behind the clock.

| Take | Recording | Usable |
|---|---|---|
| Serum 2 pluck MIDI (recorded in the old *finish me.flp*) | 17-11-23 | Bars 1–4 only (r 0.5). It doesn't match from bar 5 on. |
| Pigments chords / Maniac* preset | 17-12-22, 17-13-33 | Not usable. Old project, no match anywhere in the beat. |
| One-shot synth arrangement | 17-14-57 | Not usable, same reason. |
| Pigments #3 page view | 17-16-10 | Not used. He edits notes at bar 2.5, and the second pass shows a different, thinned pattern. |
| Pigments #4 page view | 17-17-56 | Not used. The playhead is only on screen for bars 2.5–6.5. |
| 808 Dweller | 17-18-57 | In time (r 0.77), but FL never draws the playhead in that window, so it breaks rule 4. |
| 808 Dirty Bastard | 17-19-39 | Bars 15–17. |
| Pigments #3 → #4 follow (playhead x 1362) | 17-21-52 | Bars 1–9 and 17–25. This is the main melody source. |
| CLICKS + Rum perc loop 130, arrangement | 17-22-58 | Bars 17–24, playhead x 800. |
| Full arrangement, then Smooth Operator | 17-24-56 | Bars 17–24 and 1–19. |

## Theme notes

- **Playhead colour on the red ("finish me_3") theme:** grey-teal, about (B, G, R) = (130, 130, 75). `phnotes.py` detects both this and the dark-teal variant.
- **Melody content:** the Pigments melody is mostly long held C#3 notes. The moving notes (A3 → G#3) fall on bars 4–4.75 and 8–8.75 of each section, so roll shots go there and face or plugin shots cover the held notes.
- **Taskbar check:** keep crop bottoms above y ≈ 1130. Tilted wide shots otherwise show the Windows taskbar, which `qa_all` plus a taskbar check now catches.

## Variant B (`VAR=B SEC=1|3 python3 build_dark.py`)
Face-first hook (face over the pluck / over the perc clips, slow zoom out), fewer cuts, a J Sewell plugin macro (S1:
tight on the Smooth Operator spectrum, camera travelling across), wide tilted Pigments push, end on the face over the
high notes. S3 B shows the perc clips twice (split at the open, wide through the bar-22 gap) because nothing else covers
bars 21.9-22.6 without repeating Smooth Operator back to back.
