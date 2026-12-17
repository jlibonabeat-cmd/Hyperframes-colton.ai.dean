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

## Round 4: Jack's story (`VAR=C`, 74.2 s)
1. YouTube "Reflections – 70s Psych Soul/Jazz" page with the centred hook, then a zoom into the artwork. 2 bars of the raw sample, face on top.
2. The 808 pattern, alone, face on top. 2 bars.
3. Drums full screen, no face: the drums-only playlist and audio. 2 bars.
4. Slicer chops piano roll (rec 08), song bars 9–12 (the intro chops).
5. The whole beat from bar 1 on the FINAL BEAT playlist:
   - Bars 9–10 cut to the Fruity Slicer window (rec 09).
   - It loops at bar 20.

- No text except the hook.
- The face panel is scaled to about 75% over a soft blurred copy of the same frame, so Jack sits further back. No push; colour untouched.
- New recordings:
  - 08_slicerchops: Slicer piano roll, song bars 9.2–21. From bar 13 its audio has everything but the 808.
  - 09_slicerapp: Slicer window, bars 9–15.6. An OBS popup appears at about 16.3 s.

## Round 5 (`VAR=D`, plus `BEAT9=1` for the 54 s cut)
- Face take moved to 22 s, where he's nodding along.
- Hook centred for 3 s.
- Captions: Looking for sample / 808 pattern / Drum pattern / Sample chops / Final beat.
- Sample chops: the Slicer window (rec 09) pops in over the chops roll for the last 2 bars.
- Final beat: new zoomed-out macro, rec 10_macro.
  - Song bars 1.1–29, playhead pinned at x 1188.
  - Bars 1–8 open tight on the sample and ease out.
  - The drop is shown as the full playlist width over a blurred fill.

## Round 6 (v5): three hook variants of the 1:14 cut
- Base is rendered once with `NOHOOK=1 VAR=D` and no hook. `hooks.py` then overlays each hook card (0–3 s, fading out) and muxes the audio.
- The drop is a plain full-height crop of the macro; the blurred wide panel was dropped ("looks weird").
- Every macro shot follows the detected playhead (it sweeps 838→1188 at bar 1), with xmin 826 to keep the track headers out.
- A "Sample: Reflections" caption sits on the artwork from 3.6 s.

## v7 re-cut (`VAR=F`, Jack's brief 2026-12-15): 47.0 s
- Shots, in order:
  - Hook / Looking for sample (2 bars)
  - 808 (1 bar)
  - Drum pattern (2 bars)
  - Sample chops: song 11–12, with Slicer popping in on bar 12
  - The drop at 17.3 s: face split on the first downbeat
  - Then one shot per bar: Slicer, chops, playhead push-in, drums, hats, macro, drums, the sample break with the face, 808, macro
  - The last 0.75 bar returns to the bare YouTube page, so it loops into the hook
- Per-shot face in-points via the 7th SHOTS field (`dict(face=…)`).
- `master_f.py`:
  - Level-matches each section to the final beat (LUFS per section).
  - Then two-pass loudnorm to −14 LUFS, true peak ≤ −1.5 dBTP, 48 kHz.
  - Result: every section −14.0 ± 0.2 LUFS.
- Encode: CRF 13, AAC 256k/48k. The hook is overlaid with out/hook1.png (hooks.py).

## v8 (VAR=G) — 47 s re-cut, hook 1, seamless loop
Build: `python3 audio.py` (VAR=G) → `python3 master_g.py` → `NOHOOK=1 VAR=G python3 render.py` → `sh mux_g.sh`.
- Opens on the YouTube page at 39.0 s (controls hidden after ~37.5 s); the last half bar is 37.76–39.0 s of the same take, so picture and sample run straight into frame 0.
- "Sample: Reflections" badge from 4.0 s for 2.17 s (y=1380, clear of the Reels UI).
- One-beat near-silent gap (−49 dBFS) before the drop at 17.3 s; 8% face punch + nod on the first full-beat hit (face take at 31.63 s, the strongest nod).
- Second peak: song bar 21 (sample alone, face + artwork) at 29.7 s, 0.28 s gap, drums back on the bar-13 downbeat with a punch.
- Cut-on-hit check (kick 40–130 Hz / snare 1.5–6 kHz onset flux, ±35 ms): song bars 15 and 23 have no kick on beat 1, so those cuts moved to the beat-2 snare (9.25) and the beat-4 kick (14.75). The only drums-free cut is 18.5, the drop-out back to the raw sample.
- AAC overshoot: the unlimited master (−2.9 dBTP) decoded at −0.1 dBTP on the drum-solo transients; mux_g.sh adds a 4x-oversampled limiter (0.55) → −14.1 LUFS, −2.7 dBTP after encode.
- v8.1 audio fix (Jack: pops at the changes, 0:16-0:17 too quiet, pop/cut at 0:29): mix now built by `master_g2.py` (replaces audio.py + master_g.py for G). Each part's level gain covers the whole part (no gain steps at joins); every join is a splice (incoming 3 ms fade-in on its bar line, outgoing rings 30-80 ms under it, equal-power). The break is entered from song bar 20 (the beat's own lead-in) instead of a hard 17→21 splice; the drums shot at slot 11 shows S(20) to match. Pre-drop near-silence replaced by a half-beat -9 dB breath; chops lift eases back to 0 dB inside it.

## v9 trial reel (VAR=H) — 17.3 s, payoff first
Build: `python3 master_h.py` → `NOHOOK=1 VAR=H python3 render.py` → `sh mux_h.sh`.
Opens on the full beat (song 16, face + nod, hook text), then rewinds through the story fast: YouTube sample 1 bar ("Sample: Reflections"), 808 half bar, drums half bar, chops 1 bar with a half-beat breath, drop at 9.9 s (song 13), full beat song 13-15, which runs straight back into song 16 at frame 0 (a native, seamless loop). Made for Instagram Trial Reels (non-followers): payoff in the first second, under 20 s, built to rewatch.
- v9.1 (Jack 2026-12-17: "like the start", longer sections): 46.4 s. Drop flash-forward (song 13, face nod, hook) → YouTube sample to 6.8 s → 808 2 bars → drums 4 bars (drum-solo take song 17-21, one face split) → chops 2 bars (roll then Slicer window) → final beat 8 bars = song 13-20, which loops back to the song-13 flash-forward (fill into the drop). Full-screen 808/hats rolls framed from the keyboard edge (no piano keys in shot).
