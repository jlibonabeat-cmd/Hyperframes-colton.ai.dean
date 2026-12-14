# LUCID ROOMS (C minor, 97 BPM) — Yung Melo story edit, 2026-12-14

59.4 s, 24 bars at 97 BPM, 1080x1920 at 30 fps.
- Bars 0–8 are the split (face on top, badge on the split line): Sample, 808, Drums, Chops.
- Bars 8–24 are full-screen FL Studio over the mp3, song bars 13–28 (the drop plus 16 bars).

## Inputs
| rec | what | sync | audio used |
| --- | --- | --- | --- |
| 01_sample | YouTube "Lucid Rooms" (sample pack) playback | free-running; controls hidden 37–49 s | own audio, 40.0 s, for the Sample stage |
| 02_808 | 808 piano roll, pattern mode, follow (playhead = grid left edge x 586) | clock, pattern bars 1–4.8; background turns black from bar ~3.8 | own audio (808 solo) for the 808 stage |
| 03_drums | drums playlist (with 808 track), song bars 17–21 loop, playhead pinned x 1195 | clock | none (its audio is the full mix) |
| 07_drumsolo | drums playlist without 808, bars 17–21, playhead x 1293 | clock | own audio (drums only) for the Drums stage |
| 04_final | full playlist, song bars 1–21, playhead pinned x 1358 | clock | none; mp3 used |
| 05_rim | rim roll 13–16 | clock | not used (one sparse row reads empty) |
| 06_hats | hat roll 17–21 (follow, playhead x ~586) | clock | none; mp3 used |

- OBS audio trails the clock by about 0.09 s (LAG in audio.py).
- The playlist shows the 808 clip restarting at song bar 22, so bars 22–23 map to 808 pattern bars 1–2.

## Build
```
python3 audio.py        # out/mix.wav
python3 render.py       # out/video.mp4 (streams frames to ffmpeg); TEST=1 renders 3 stills per shot to test/
ffmpeg -i out/video.mp4 -i out/mix.wav -filter:a volume=-0.8dB -c:v copy -c:a aac -b:a 320k -shortest out/lucid.mp4
```
Clock OCR and the run fits reuse `../iris/` ocr_all.py, cook_clock_ocr.py and fitmatch.py, with RATE = 97/60*4.

## Round 2 (2026-12-14)
- Badges now have a white background with black text.
- **A:** the Sample stage opens wide on the YouTube page (logo plus the "70s Psych Soul/Jazz … Vintage Sample Pack" title), then zooms into the artwork.
- **B** (`VAR=B`, 29.7 s), Jack's alternate concept:
  - Hook text, wording unchanged: "Making a Detroit beat but it's with a 70s psych soul sample", top right over the guitars, for 2 bars.
  - Stages: Sample (raw YouTube audio, 1 bar) → Chops (mp3 bars 11–12) → Bass (808 alone) → Drums (bouncy hat roll + drums-only audio) → Full beat.
  - Full beat is song bars 17–20, then bar 21 (the sample alone) over the YouTube artwork, so it loops back to the raw sample.
- **B round 3** (66.8 s):
  - No on-screen text.
  - Stages in the split: Sample 1 bar, Chops 2, Bass 2, Drums 2 (the drum pattern).
  - Then the whole beat from bar 1 to bar 20 in one take from the FINAL BEAT recording: bars 1–12 tighter on the sample track with a slow push, then reframed wider on the drop at bar 13.
  - The renderer now streams frames (no whole-shot buffering) and only loads face frames for the split shots (memory).
