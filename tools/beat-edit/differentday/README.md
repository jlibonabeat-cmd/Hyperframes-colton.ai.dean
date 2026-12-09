# DIFFERENT DAY (140 BPM), edit from 0:24 (bar 15) to bar 25 (0:41.1)

**Structure:** pre-drop bars 15-16, drop at bar 17 (0:27.4), breakdown from bar 25 (the edit ends there and loops).

**FL layout:** the clock sits further right in this session, so the OCR crop is `crop=150:46:942:3` (see ocr_all.py).

**Roll views:**
- 808, snare, clap and cowbell: smooth follow with the playhead pinned at the grid edge (x 92). Onsets come from `edgehits.py`: note pixels appearing just right of the line. px/step is about 94 (808).
- Hats and pre-drop snare: page view with a sweeping playhead.

| bars | shot |
|---|---|
| 15-16.25 | macro (labelled "basic use before drop") |
| 16.25-17 | pre-drop snare roll (notes 16.62-16.75) |
| 17-18.07 | DROP: phone reaction cam + 808 (hits 17.0-17.75 + held note) |
| 18.07-20.75 | hats. Camera starts with the playhead on the right so the roll it just played stays in view through the 18.3-18.6 rest, then leads the rolls at 19.5-20.25 |
| 20.75-22 | 808, dynamic zoom (hits 21.0-21.75) |
| 22-23.5 | Smooth Operator master (labelled "use sparingly"): used once, camera travelling across the curve |
| 23.5-25 | reaction cam + 808, clean loop |

**Face:** IMG_0291 phone reaction cam, sped up 1.07x so the ~65 BPM nods sit at half-time of 140. Offsets 2.55 / 12.65 s are nod bottoms.

**Not used:**
- Snare pattern (05): one roll every 4 bars, otherwise an empty grid.
- Clap (06) and cowbell (07): a single tiny tick per bar, so they read as empty rolls.

**Face clip prep (graded cap clip, HLG HDR):**
`ffmpeg -i copy_A886...mov -an -vf "setpts=PTS/1.1,fps=30,zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" -c:v libx264 -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 extra/face_cap140.mp4`

Without the tone-map step the HLG footage comes out pale.

**2026-12-09 re-cut:** starts on the drop (bar 17, 0:27.4) and runs to bar 27 (0:44.6), about 17 s.
- Bars 25-27 are the breakdown (drums and 808 out, no OBS footage), shown as a full-screen vibing face (`FACEFULL`, slow push).
- `VAR=A`: graded cap clip (regraded 2026-12-09 with a softer filter: copy_EDA4E031...mov, same take as copy_A886). Face offsets 5.03 / 15.12 / 8.24.
- `VAR=B`: graded no-cap clip (copy_EA853...mov). Sped up 1.07x, FY0 470, face offsets 9.38 / 12.4 / 15.73.
- Both clips are HLG HDR and get the tone-map step (see above).

`VAR=C` (2026-12-09), regraded cap clip:
- Drop on the 808 MIDI full screen.
- Face + hats at 18.07.
- Snare fill cutaways for 19.75-20.375 and 23.75-24.375. They cut in just before each roll and out as soon as it's played (grid empty after).
- Face + 808 at 20.375, hats at 22, 808 at 24.375.
- Full-screen face breakdown at 25-27.

Snare view: no tilt, because tilt exposes the keyboard strip. xmin=91 keeps the pinned playhead line at the frame edge.
