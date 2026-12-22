# NOTHING TO SAY (D minor, 155 BPM) — Young Kio-style edits, Dec 22 2026
Brief: start ~0:24, 16–20 s; the 808 take carries it; Young Kio style but doesn't have to stick to it; 1–2 edits first.
- Window bars 17–28 (0:24.8–0:43.4, 18.6 s). Takes: 808s (Pattern 6, bars 17–25.8), 808s pattern 4 (25.1–33.2), snare (17–25).
- Young Kio reference (screen recording of @youngkio reels): face panel fixed on top (~31%), FL below cycling views about every
  1–2 s (rolls with the keyboard, playlist, mixer, plugins); the face never cuts.
- Face = LUCID take slowed 0.8x (97 → 77.5 = half-time of 155), 600 px on top, continuous inside each section
  (bars 17–25 = orig 16–26 s, bars 25–29 = orig 33.5–38.5 s; cuts only at the pattern change).
- Light FL theme: `phlight.py` tracks the pink playhead (sweeps, then parks at x≈1020).
- A: 4 long holds (808 + velocity · snare · 808 tight · pattern-4 808 wide). B: a new view every bar (12 shots).
- Master clips (+2.6 dBTP decoded): output = −3 dB + 4x-oversampled limiter (−1.2 dBTP).

## v2 (Jack): bigger face, motion transitions, no squint footage
- Face panel 600 → 820 px ("need more of me"), source rows 300–1220 of the 1080x1920 face.
- Motion transitions (A at bars 21/23/25; B every 2 bars): the incoming view plays FULL SCREEN for 2 beats with a whip/zoom
  in + zoom-out settle + tilt, then the split (face) comes back ("remove me until the motion is over"). Split shots drift
  (push in/out ±8–12 %, tilt ±1.5°).
- Face sections moved off the squint/side-look (0.8x clip ~31.8–33 s and 43–48 s): bars 17–25 = 0.8x 19.0–31.4, bars 25–29 = 0.2–6.4.

## SHORT (retention cut, VAR=S, `SLOW=1 bash run.sh S`)
- Bars 21–28, 12.4 s, loops 29 → 21 (both 4-bar phrase starts with the sub hit).
- Opens on the sub hit at bar 21 (808 tight + punch), changes at 1.6 / 2.3 / 3.1 s, the pattern-4 808 lands at 6.2 s.
- Motion transitions at beats 4, 12, 16, 24 (full screen, face off until settled).
- `SLOW=1` in assemble.py adds one lighter blurred frame before and after each whip/zoom and starts the settle shake a frame later (Jack: v2 transitions "a tad fast").
