# Cookup edit (one long OBS session → short reel)

For a single long screen recording of a whole session (e.g. 35 min, 1920x1200/60) plus the finished sample/beat.
Used for "In the dark" (162 BPM, Dm), Nov 30.

1. **Getting a >limit file in:** split losslessly on Jack's laptop (device shell: `ffmpeg -c copy -f segment
   -segment_time 290`), stage the parts, rejoin with the concat demuxer.
2. `cook_clock.py 2` — coarse FL clock OCR (2 fps) over the whole session → every playback run (tempo, PAT/SONG).
   FL header in this layout: clock crop `fr[3:49, 890:1040]`.
3. `fine_clock.py` — 10 fps OCR in the windows worth using → `runs_fine.json` (pos_steps = rate*t + b per run).
   Runs before a tempo change (166 → 162) still work: shots are placed by *pattern position*, not seconds.
4. `locate.py` — matches session audio against the sample (only useful for SONG-mode playback; it showed the
   recording's audio lags FL's clock by ~135 ms, so sync from the clock, not the audio).
5. `build_cookup.py` — shot list (bars, view, run, pattern position). Roll views track the measured playhead;
   sparse patterns (Pigments stabs) use a fixed frame on the note cluster instead (following the playhead scrolls
   sparse notes out → empty grid). Final shot: note zoom + exit rush. `assemble.py` — whips / zoom-blur + settle
   shake + sample audio; then `beat-edit/fin_impact.py` and `beat-edit/fx_overlays.py` (Jack's CapCut looks).
Check views change mid-run (he zooms / pastes / opens the channel rack or Slicer over the roll): measure the
loop-end x and note clusters per run before choosing windows.
