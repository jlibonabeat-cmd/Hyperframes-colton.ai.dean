# FINISH ME (rough 04122026 "BEAT USING KIT finish me"), 147 BPM

Starts at 0:24 (bar 15.75) with the macro before the drop; the drop lands at 0:26 (bar 17).
- V1 (`VAR=A`): bars 15.75-25, 0:24-0:39.
- V2 (`VAR=B`): bars 15.75-33, 0:24-0:52.

New in build_fm.py: **stacked views** (`stack=[...]`, each sub-view has `panel=<px>`, and `"FACE"` is a face panel). Several MIDI parts play together, in time, one above the other.

| bars | V1/V2 shot |
|---|---|
| 15.75-17 | macro (arrangement), drop clips coming in. The only macro shot |
| 17-19 | DROP: face / 808 Crypt / snaps (triple stack) |
| 19-21 | perc loop clip / 808 IKIGAI Spinz (Pattern 7) |
| 21-23 | 808 Crypt full (playhead at grid edge, auto-scroll) |
| 23-25 | face + perc loop re-entering (V1 ends here) |
| 25-27 | 808 Seraphim / IKIGAI Spinz stacked (Pattern 6, they trade bars) |
| 27-29 | chops MIDI (Risky slices) |
| 29-31 | 808 IKIGAI Spinz (Pattern 6) |
| 31-33 | face / Seraphim / Cvlr Enhanced (V2 ends) |

**Sync**
- Clock OCR gives runs.json; every take sits at the usual -0.1 s.
- Pattern 6 bars 25-32 match bars 9-16 (spectra r 0.96-1.0, except bars 15 and 31). So the chops (rec 02) and Spinz (rec 03) takes recorded at 9-16 are shifted by +16 bars, as Jack said.
- In the all-808 take (rec 12) the piano roll switches channel by bar: Spinz / Cvlr / Seraphim. Cvlr is on screen at bars 31.04-32.94 (`smin`/`smax`).

**Not used**
- Kick (rec 06): tiny ticks.
- Snare (rec 05): the pattern is off-screen to the left.
- Cvlr single take (rec 08): 2 bars only.
- Pattern-6 macro (rec 13): one macro shot per edit is enough.

V3 hook cut (`VAR=C`): bars 25-33 (0:39-0:52), the 4-808 rotation. Seraphim / Spinz / Seraphim / Cvlr, cut on each 808 change.
- Face splits use the phone reaction cam (IMG_0291.MOV: 4K portrait, 60 fps, audio is not this beat).
- Prep: `ffmpeg -i IMG_0291.MOV -an -vf "setpts=PTS/1.12,fps=30,scale=1080:1920" extra/face_rx.mp4`. The 1.12x speed-up moves his ~65 BPM nods to half-time of 147.
- Settings: FY0=600, FACE_TGT=(760,830), facez (1.15, 1.0) because the head is bigger than on the webcam. Face offsets are picked on nod bottoms (ys.npy), so a nod lands on each split's downbeat.
- Frame 104: the source has a dropped OBS frame, patched by copying frame 103.
