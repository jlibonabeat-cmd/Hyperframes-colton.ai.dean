# Deep In The Water (153 BPM, Fm) — J Sewell edits, Dec 4 2026

**Request:** two pieces of about 13 s each (the first and second 13 s), plus a variant of one of them.

**Window:** bars 1–8 and 9–16, each 12.55 s, an 8-bar clean loop.

**Run:** `SEC=1|2 [VAR=B] python3 build_deep.py && python3 assemble.py`, then `fin_impact`.

## Sync

- Every take matches the mp3 at the FL clock position (per-bar spectral r 0.94–0.99).
- The recorded audio sits 0.15 s behind the clock.

| Rec | Label | Used |
|---|---|---|
| 01 | macro | Follow mode, playhead pinned at x 836 (left grid edge), bars 1–17. |
| 02 | Pigments_CHORDS | Follow mode, playhead x 1018. Chords change at bars 4, 5 and 8 (+8). Held chords look frozen, so these shots get a tilt and push. |
| 03 | serum_lead | Not used: the clock never moves (no playback). |
| 04 | bass | Not used: the playhead is never visible, and the notes are long held notes. |
| 05 | FLUTE | Zoomed playlist, playhead x 836, bars 1–9. The '#2 Wet Flute Diamonds' clip arrives at bar 2.38. |
| 06 | bass_pattern_putting_in_d_notes | Page view, playhead sweeping, bars 4–9. He changes the view at bar 3.5, and draws the D#3 at bar 7.97, so only source bars 3.95–7.95 and 8.1–9 are used. Reused for bars 9–16 with shift −8, because the bass and chord notes match by picture (IoU 0.98–1.0). |
| 07 | smooth_operator | Window x 567–1537, y 213–800. He moves the window at bar 13.85. |

## Notes

- Bars 9–16 have no flute.
