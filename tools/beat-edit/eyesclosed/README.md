# Eyes Closed (127 BPM, Dm) — J Sewell edit A, Dec 3 2026

**Window:** "the first 15 s" = bars 1–8 = 0:00–0:15.12, an 8-bar loop. The output is 15.1 s, 0.1 s over the 15 s max, so that it ends on the bar line.

**Run:** `python3 build_eyes.py && python3 assemble.py`, then `fin_impact`.

## Sync

- Every take matches the mp3 at the FL clock position (2-bar blocks: r 0.86–1.00 in the 30–1000 Hz band).
- The recorded audio sits 0.12–0.16 s behind the clock.
- The first ~0.15 s after each loop start still carries the previous loop's tail.
- The 808 pitch per 16th in 07 (follow) and 08 run 1 (zoomed) is identical to the mp3.

| Rec | Label | Used |
|---|---|---|
| 01 | MACRO_SHOT | Follow mode, playhead x 586. Used for the opener and the flute clip entering bar 2.93. |
| 02 | sample_chops_fl_slicer | Follow mode, playhead x 706. Chops MIDI, plus a face split. |
| 03 | manually_putting_in_chops | No playback (clock stopped). Not used. |
| 04 | putting_in_flute_phrase | He moves the flute clip during playback. Not used. |
| 05 | putting_in_synth_accent | Run 1 (bars 5–9) has a stable zoomed kalimba clip, playhead x 1068: used for the kalimba entry. Run 0 has constant view changes. |
| 06 | synth_accent | Accent soloed: the other tracks, flute included, are greyed out, and the take's audio is -50 dB. Not used. |
| 07 | picking_808_then_follow | Follow mode, playhead x 1020, bars 1–9. |
| 08 | putting_in_808..._only_zoomed_in_part | Run 1 is the zoomed part. He draws A#5 at bar 4.41, so only bars 4.45+ are used: the D5 → A#5 fill. |
| 09 | effects_and_mixer | Run 1 bars 2.5–6: ShaperBox 3 (pan) on the chops. Mixer shots not used. |
| 10 | smooth_operator | Window at x 503–1475, y 160–735. |

## Notes

- **Caption zone:** the chops and 808 rolls have low notes near the velocity lane, so the crops are raised (CHOPS top 385 / h 515, B808Z top 225).
- **Held notes:** a held 808 note (bar 7.3–7.95) read frozen in follow view, so bar 7 uses the chops (with a punch) and then the wide macro.
