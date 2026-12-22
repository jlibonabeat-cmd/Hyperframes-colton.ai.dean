# CENTRE STAGE (A minor, 146 BPM) — J Sewell edits, Dec 21 2026

Jack's brief: three edits (one from the start, two later), **calmer cuts**, no text, 9:16 for IG. Face = the LUCID ROOMS
take (copy_72D85E1C…mov, SDR, colour untouched) slowed to **0.75x** with frame blending so his ~97 BPM nods land on the
73 BPM half-time of 146; face in-points snap to a nod (`look/nods.npy`). Face only in splits.

- A = bars 1–8 (13.2 s): face+chords · bass · chords · face+bass (cuts on the chord/bass changes at 2.75 / 5 / 6.75).
- B = bars 17–24 (13.2 s): face+Serum lead one-shot (playlist) · bass · one-shot playlist · face+bass.
- C = bars 33–48 (26.3 s): macro (texture dive enters) · face+bass · macro tight (opposite tilt) · bass (punch) ·
  face+chords (Pattern 1 back at 41) · vocal chop playlist · ShaperBox Pan · face+bass.

## Arrangement (from the full-loop macro, 10_macrofull)
1–8 Pattern 1 (chords+bass+808) · 9–16 Pattern 6 (chords) + vocal chop · 17–24 Pattern 5 (bass+808) + Serum lead
one-shots · 25–32 Pattern 6 + drum loop + glitch arp (no 808) · 33–40 Pattern 5 + texture dive · 41–48 Pattern 1 + vocal chop.
Chords only reused where Pattern 1/6 play; bass where Pattern 1/5 play (sub band r 0.93–0.99 bar for bar vs bars 1–8).

## Sync
- Clock OCR (crop 150x46 at x 915 on this layout). Tesseract drops the first digit of 2x/4x bars ("27"→"17"): `mkruns.py`
  repairs readings by continuity, then whole runs by their neighbours.
- Every take's own audio matches the beat at its clock position (log-band spectrogram, sim 0.92–0.97, `locate3.py`).
- FL draws the playhead ~50–60 ms behind the audio: `PIC=0.05` s added to source times (checked on the bass G#4 at bar 4.5).

## Takes
| take | used | notes |
|---|---|---|
| 01 LEAD (Serum 2 #2) | no | zoomed so far in that the notes are tiny and the playhead is pinned off-screen (auto-scroll) |
| 02 Chords | no | playhead visible only bars 1–3.7 / 4–4.8, then pinned behind the keyboard; 03 is the same channel, cleaner |
| 03 Chords 2 | yes | static sweep to bar 2.5, then follow mode with the playhead parked at x 690 |
| 04 bass (Pigments) | yes | whole 8-bar page, 212 px/bar, playhead sweeps (run 2, t 11.8–25.4) |
| 05 bass pattern | no | zoom/scroll changes and notes selected (pink) mid-take |
| 06 vocal process | C | vocal chop playlist bars 9–13 → reused at 41–45 |
| 07 ShaperBox | C | Pan tab src 8.9–11.1 / 13.2–15.5, Filter 11.25–13.1 / 15.6+; C uses Pan at src 13.5–15.25 (half-bar shift keeps the 1/2-note LFO phase) |
| 08 synth one-shots | B | playlist bars 17–25, playhead parked x 810 |
| 09 macro | C | bars 25–41, playhead parked x 1254 |
| 10 macro full loop | map only | zoomed out to ~40 bars on screen: used to map the arrangement |

## Run
`bash run.sh A|B|C` → out/CS_<V>.mp4 (build → assemble → fin_impact), then `python3 qa_cs.py`.

## v2 (Jack, Dec 21): A and B to 16 bars, new openers, livelier face
- "A and B too short, the melody can't develop" → A = bars 1–16, B = bars 17–32 (26.3 s each, like C).
- "A's first shot (face + chords) isn't right" and "the first five seconds are disengaging" → A and C now open on the
  bass roll full screen (moving notes + push-in on each bar; no tilt on page-start shots, or the rotated crop shows the piano keys).
- Face: he wants moments where he "looks more interesting" → in-points from the most animated stretches of the slowed
  clip (head motion per 3.7 s window): 18.3, 28.3–30, 45.2, 49.0 s; avoid 35–41 (leaning back, out of frame).
- A: bass · chords · face+bass · chords · vocal chop (enters at 9) · face+ShaperBox Pan (src +2.5 bars, smax 15.42) ·
  vocal chop (4-bar loop, -4 bars) · face+chords.  B adds 25–32: macro (drum loop + glitch arp enter) · chords (-24) ·
  macro tight, opposite tilt · face+chords.

## v3 A (Jack, Dec 21): "at ~13 s the audio shot stops on its first frame, looks jittery"; C was his favourite
- The vocal playlist take only starts playing at bar 9.10, so the bar-9 shot held its first frame for ~6 frames (smin clamp).
  A's second half is now: face+ShaperBox Pan (src 9.0-10.75, already playing) · vocal chop (src 10.75-13) · chords (-8) ·
  face+vocal chop (-4 bars, src 10.75-13). Every shot moves from its first frame (frame-diff > 1 on every first frame).
- Rule: never start a shot before the take's playback begins; a clamped/held start reads as a stall. Pick a source window
  that is already playing, or a different element.

## D — captions version (Dec 22): "Making a sample for Don Toliver", more captivating
Build: `python3 audio_d.py` → `AUDIO=out/mix_D.wav bash run.sh D` → `python3 captions_d.py out/CS_D.mp4 out/CS_D_cap.mp4`.
- 27.9 s. Flash-forward: 1 bar of the drop (song 17, face + lead one-shot, hook) → rewind to the sample (song 9–16:
  chords, vocal chop, face + ShaperBox pan, chords) → the drop (song 17–24: bass, one-shots, face + bass, full-loop macro
  showing what's next). Bar 24 loops back to the bar-17 flash-forward (same pattern restarting).
- Audio: song 17 (1 bar) spliced onto song 9–24 (3 ms in, 30 ms ring-out, click ratio 0.37 at the join); master level untouched.
- Captions (Inter ExtraBold, white pill, black text): hook centre 0–2.6 s; "Chords", "Vocal chop", "ShaperBox on the vocal",
  "Now the drums + 808" on the split line (y 800); "Final beat" centre at the drop. Nothing in the bottom 25%.
