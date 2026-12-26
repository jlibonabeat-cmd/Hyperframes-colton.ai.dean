# PREFERENCES — Your Video Taste

Your accumulated taste for video work in this workspace. Populated over time via the `/feedback` skill.

**Read this file BEFORE every video task.** Apply the rules as overrides — they win over default skill choices and `MOTION_PHILOSOPHY.md` defaults when there's a conflict. If a section is empty, fall back to skill defaults.

Each bullet should end with a date in parentheses — that traces back to the per-session log under `_reference/feedback-logs/`.

> 🚧 **This file starts empty.** It fills in automatically as you finish videos and run `/feedback` to capture what worked and what didn't. The more you use it, the better the workspace matches your taste without you repeating yourself.

---

## ⚠️ Ask which edit style before EVERY new edit (2026-12-11)

Jack runs several reel formats. When new footage or a new beat arrives, **ask which style it's for before building anything**. Don't default to J Sewell. Ask one short question (AskUserQuestion) listing:
- **J Sewell DAW edit**: the default so far, and **no on-screen text**. Use the `jsewell-style-edit` skill plus the rules below.
- **Best of Wavs**: waveform sample loop.
- **Yung Melo**: face + screen cook-up with stage badges.
- **Prod Joa**: AI-reaction layer build.
- **Wonderlust**: sample-flip banner.
- **Lasik loop montage** (added 2026-12-15): a 3–4 s looping lifestyle + studio montage in a square frame on black, no on-screen text, with "keep or scrap?" as the caption. Use the `lasik-loop-montage` skill.
- **Loop reel**: the `loopvault-loop-reel` skill.

The full breakdowns and prompts are in `_reference/edit-styles/producer-reel-formats-2026-12-11.md`.
- The text-led styles use on-screen text. That's allowed there, and only there.
- His standing rules still apply in every style:
  - his colour untouched (HDR tone-map);
  - the face only ever split with the screen;
  - every shot relevant to what's heard;
  - playhead lines visible;
  - start on the drop / strongest moment;
  - loop on a bar line.
- If he already named the style in his message, don't ask again.

### Jack's Yung Melo story format (LUCID ROOMS, 2026-12-14)
- **Story order he set:** sample → 808 on its own → drums on their own → sample chops (the beat's intro) → the drop, holding at least **16 bars post-drop**. This style starts on the sample, not the drop.
- **Layout:** him on top for every build stage, with only the screen below changing. A badge on the split line names each stage (Sample / 808 / Drums / Chops). **The full beat goes full-screen FL Studio** (no face), with a short "Full Beat" badge on the drop only.
- **Sample stage:** 3–8 s of him listening to the source (2 bars, about 5 s).
- **Each stage plays that element alone.** The OBS audio is usable as the solo audio only when the take really is solo (pattern-mode 808, or a drums-only take). Song-mode playlist takes carry the full mix, so ask for a solo take/export before building. The full beat is dubbed to his mp3.
- **The Drums stage shows the whole drum pattern** (the drums playlist: snare, rim, open hats, perc, hats), not just the hi-hat roll. Jack, 2026-12-14: "you're only showing the hi-hat, not the drum pattern". The hat roll can go in the full-beat part.
- **Story v2 (2026-12-15):** producer browsing YouTube finds the sample (face on top, hook centred) → 808 (face on top) → **drums full screen, no face** → about 4 bars of Slicer chops → the whole beat **from bar 1** on the playlist. **No text other than the hook**, and no stage badges.
- **Face size:** in splits he must not look too big. Scale the take down (about 75%) instead of cropping it full-width, and don't push in on his face.
- **Don't commit to an edit until all the footage for the story is in.** List what's missing first.
- **No blurred-fill panels for the DAW** (2026-12-15: the wide macro over a blur "looks weird"). Fill the frame with a real crop. The playhead must be visible from the first frame of every playlist shot: track it, don't pin it.
- **Reels safe zone:** captions stay out of the bottom ~25% (Reels caption/UI). The "Final beat" caption goes in the centre of the frame. Always render at least 1080x1920.
- **Name the sample on screen** ("Sample: Reflections") when the story opens on a found sample.
- **Hats/rim rolls fill the full-beat part** when they show notes. A rim roll with one sparse note row reads empty, so use playlist/808/hats instead.
- **Audio joins must be inaudible** (v8, 2026-12-15: "pops and cracks when there's changes"). Splice every source change (short fade-in on the bar line, outgoing part rings under it), never step a level gain at a join, and enter a break from the beat's own lead-in bar rather than a hard splice. No near-silent gaps: a pre-drop "gap" is a short dip (half a beat, about -9 dB), not silence.

---

## DAW reel hard rules (distilled from In the dark + Frequencies, 2026-12-02) — check EVERY one before sending

**Footage & sync**
1. **Prove every take is in time before using it**: correlate the take's own recorded audio with the master at the
   same pattern position (`tools/cookup-edit/runmatch.py`). Early drafts / patterns he changed later are NOT the beat.
   Silent OBS audio -> FL clock only, and only song-mode or pattern positions that really repeat.
2. **Check coverage against his window first.** If the takes don't cover the bars he asked for, say so before
   building. Borrowed footage (other bars) only as no-note filler, and tell him.
3. If an attachment he mentions didn't arrive, say so plainly instead of guessing.

**Roll shots**
4. **The blue playhead line is visible in every roll frame.** Follow the measured playhead path (including its run-in
   from the page start); for play-at-the-keyboard-edge rolls keep a strip of keys in frame (they light up as notes
   play). No toolbar or velocity lane in full-screen rolls.
5. **No page ends**: notes must run to the crop edge. If a take runs out, re-source the same notes from an earlier
   repeat (verify the overlap).
6. **Show a roll only from the bar its notes play.** Never pad with the playhead travelling toward notes.
7. Never hold one roll for 4 bars in a short reel; keep cutting ~every bar to the end.
7b. **Note zooms keep the playing note well inside the frame.** A punch-in that leaves the held note at the top edge
   and an empty grid reads as broken (Let Go of U A, 0:11-0:13). Measure the note rows at the playhead per beat and
   let the zoom lean toward the note being played, with the whole phrase in view; never zoom past the melody's range.
   A roll sitting on one long held note (melody or sub bass) reads as a frozen frame: cut away or keep it moving.

**Pacing: calmer (2026-12-07): "a lot of the edits recently are a tad too busy, cuts are too frequent"**
- Recent edits (Dark Knight, Eyes Closed, Deep In The Water) ran 8–10 shots in ~13–15 s. That's too many.
- Aim for about 5–6 shots per 15 s: hold each 2.5–3.5 s (≈ 1.5–2 bars), and nothing shorter than ~1.5 s.
- Let the camera move (tilted slow push/pull, pans across plugins, face zoom-outs) carry the energy instead of cuts.
- Cut only where something new enters (an element's first note, a section change, a drop). Never cut just to fill time.
- Jack's clarification: "a cut every few seconds should suffice", BUT when the music itself is changing fast (a bassline note
  change, chord changes, a run of new elements) a faster cut sequence is fine, with each cut landing on one of those changes.
  The cut rate follows the music, not a quota. Before building, list the musical changes per bar; fast runs only go there.
**Roll shots must show the tracking line (2026-12-08, FINISH ME):** "doesn't actually show the tracking line of where we are following the midi so feels disengaging".
- Never use a roll stretch where FL hides the playhead (auto-scroll pins it behind the keyboard). Check `ph_XX.json` for None across the window.
- If that bar repeats in the audio, borrow an earlier pass where the line is visible (shift_bars, band spectra r >= 0.96).
- Also diff note masks on static-page rolls: Crypt had a note drawn in mid-take (bar 18.43), which is now excluded.
**No stacked piano rolls (2026-12-08, FINISH ME):** "not sure about this double screen section with 2 FL Studio parts".
- Two FL panels on top of each other read badly: one is always idle or looks out of sync.
- Use one roll per shot. When 808 parts trade bars, cut on each 808 change instead.
- Face + one FL panel splits are fine.
- He asked for "a more dynamic zoom tracking shot on the MIDI" instead: `dyn=(z0, z1, period_beats)` pushes in on the playhead each period, with a quick pull-out on the beat.
- Keep z1 <= ~1.3 and the playhead ~20% from the left, so upcoming notes stay in frame.
**Show the 808 that is actually playing (2026-12-08, FINISH ME):** Jack: "the midi notes are right up to this point then you need to change the part to be on the selected parts that are greyed out"; "pointless shot no note is hit".
- When several 808s share a pattern, the grey ghost notes in one channel's roll are another 808 playing. Cut to that channel's roll for those notes ("temporarily change to the other 808 midi").
- Before planning, build a per-16th "who plays" map from each recording's bright notes (`tools/beat-edit/finishme/layout.py`: step = s_now + (note_x - playhead)/px_per_step, voted over frames).
- Never hold a roll after its last note in that bar.
- A shifted take only counts if its notes land on the playhead at the same steps. Matching full-mix audio isn't enough: the FINISH ME Spinz take from bars 9-16 had its notes later in the bar than bars 26/30.
**Phone reaction cam is fair game (2026-12-08, Jack sent IMG_0291):** "you could use footage like this also for future edits".
- The footage: a 4K portrait phone shot of him listening, nodding and screw-facing in the studio (beige hoodie, black fleece).
- Use it in face splits, and especially as a hook: open on a reaction (side-eye or screw face) over the first big hit.
- Its audio is usually a different track, so don't sync to it. Instead match his nod tempo to the beat: measure the nods, speed the clip up or slow it down (e.g. 1.12x for 147 BPM), and pick offsets so a nod bottom lands on the shot's downbeat.
- The head is bigger than on the webcam. Jack found 1.15x "too zoomed in, we need to seem a bit further away", so show the full frame width (facez 1.04 to 1.0) with the desk in view. For wider shots, the phone has to be placed further back when filming.
- Keep using the webcam face clip too. Never mix outfits within one edit unless he says it's fine.
**Every shot must be relevant to what you hear (2026-12-09, DIFFERENT DAY):** Jack said the pre-drop snare roll (4 tiny notes waiting off to the right of the playhead) and the Smooth Operator master shot "have no relevance".
- A roll shot only earns its place if its notes hit the playhead while you can hear them. Notes sitting off to the side waiting don't count.
- Master-chain plugin shots (labelled "use sparingly") are optional. Leave them out unless there's a clear moment for them; another roll of a playing element is better.
- New face clip (copy_A886...mov, 1080x1920 30 fps, blue cap + guitars): his preferred footage from now on. Speed it up so his nods match the beat (1.1x at 140 BPM) and use FY0=500, FACE_TGT=(790,880). Trim the start (sitting down) and the end (reaching for the phone at ~27 s).
**Never change his colour (2026-12-09):** Jack grades his phone clips himself ("leave the colour exactly as I've left it"). The first cap-clip cut made him "look pale".
- The cause: iPhone clips are 10-bit HDR (HEVC, HLG, BT.2020), and squashing them straight to 8-bit drains saturation and warmth.
- Always check `color_transfer` with ffprobe. For `arib-std-b67` (HLG), convert with:
  `zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
  and tag the output as bt709.
- Before delivering, compare a face frame from the edit side by side with his file.
**Start on the drop (2026-12-09, DIFFERENT DAY):** "start at the drop not 2 seconds before, and lengthen the later part instead".
- Open right on the first hit of the drop. No pre-drop macro lead-in unless he asks.
- Spend the length at the end instead. When the recordings run out at a breakdown, he chose a full-screen vibing shot of himself (phone clip) for 2 bars, cut on the bar so it loops.
- This is an exception to "never full-frame face": it's fine on the 9:16 phone clips in a breakdown.
**Never show him alone (2026-12-11, RICO):** "shots of just me are a bit disengaging as it doesn't involve the production, so only ever have me in a two-shot where it's the screen and me, never me alone".
- The face only ever appears in a split with a DAW panel that's playing (roll or plugin).
- No full-screen face shots, including breakdowns. This supersedes the 2026-12-09 breakdown exception.
- He also preferred the cap clip over the no-cap one for RICO.
**Young Kio style (2026-12-22, NOTHING TO SAY):** face fixed on top with FL below, face never cutting inside a section. Jack wants the face panel bigger than Kio's ~31% (use ~820 px of 1920). Motion transitions (whip / zoom) play the DAW full screen until the move settles, then the face split comes back. Jack approved NTS v2 A and B ("i like these edits"). The whip/zoom transitions read a tad fast but are acceptable; for future edits lengthen them slightly (e.g. ~8–10 frames instead of ~6) unless he asks otherwise. Don't use the LUCID-take moments where he squints/side-looks (0.8x clip ~31.8–33 s, 43–48 s; original ~25.5–26.5 s, 34.5–38.5 s).

**Educational / theory reels (2026-12-26, R&B chords):** Jack wants them framed as bridge marketing: open on a producer's problem ("your 90s R&B chords sound too perfect?"), say why it happens ("stuck inside the scale"), show the fix on the roll (the outside note, highlighted), explain *why* it works (E# a half step below F# wants to rise), and end on the payoff (the resolve) on screen.

**Short reels (2026-12-22, NOTHING TO SAY):** a 12 s cut that swapped views every bar with several whip moves "wasn't that good": it swapped without showing anything happening and didn't feel in sync. For shorts: fewer transitions (1–2), the move is a zoom into the MIDI or a zoom to change shot, hold views where notes keep landing, and make the clip a journey through the beat's changes (e.g. every bassline) with the face on top. Sparse rolls (thin snare ticks) read as empty: frame them tight or keep them short.

**CENTRE STAGE feedback (2026-12-21):**
- 8-bar (13 s) edits were "a bit too short, the melody couldn't develop" on this melodic beat: make melodic-sample J Sewell edits 16 bars (~26 s at 146 BPM).
- Don't open on a face + held-chord split: "the first five seconds are disengaging". Open on a roll with moving notes (bass/melody) and a push-in.
- Face shots: pick the moments where he "looks more interesting" (nodding, head tilts, screw face), measured by head motion, not just quiet listening.
- Never start a shot on a take's first frames before its playback runs (a held start frame reads as "jittery", A v2 at 0:13). Use a window that's already playing. C (bars 33-48: bass roll → arrangement → face+bass → arrangement → face+chords → vocal chop → ShaperBox → face+bass) was his favourite: "a bit more interesting".
**Minimum 2 s per visual (2026-12-14, IRIS):** "a visual change once every 2 seconds at most, no more frequent than that".
- No shot shorter than ~2.0 s. At 132 BPM that's about 1.1 bars, so cut on whole bars and hold the faster-run exception for nothing below 2 s.
- Macro, mixer and plugin shots are used sparingly (at most 1-2 per edit). The piano rolls carry the edit.
- Fewer transitions too: hard cuts on note entries, and at most 2–3 whips/zooms per edit.
- Confirmed on In Waves A (2026-12-07, "love this"): 6 shots in 14.7 s, each cut on a bass/chord/phrase change, the
  Serum preset we sell shown once in a face split with the camera travelling logo -> preset name (soft promo), ending on
  face + plugin. Variant B used the footage A left out (Pigments synth page, ShaperBox filter page, Serum full screen).
- Sample / loop content for TikTok and IG (9:16): keep it short for retention. One 8-bar phrase (~13–15 s) that loops beats a
  30 s piece.

**Preferred structure (Let Go of U C, 2026-12-02 — "I massively prefer this style")**
- Hook: wide tilted macro until the first element lands, then that element's MIDI on its first note.
- Face split EARLY (~0:02-0:04) with the instrument's plugin GUI as the melody enters, held ~2 s (not saved for later).
- Fewer, longer shots (~11 shots / 13 s, 2-5 beats each); no shot sits on a single held note.
- Plugin GUIs get a slow camera travel (preset name/logo <-> keys lighting up) instead of a static frame.
- A second quick macro with the OPPOSITE tilt as the bridge into a returning element; the returning element's MIDI
  comes back on a hard cut with a zoom punch on the note.
- End on the face + a plugin with a clean bar-line cut that loops. No exit rush / flash at the end. Only one light FX
  (warm burn on the vocal entry).
- Make this the default (variant A) for new DAW reels; offer the exit-rush ending as the alternative.

**Full-screen plugin shots: zoom OUT (Dark Knight v1 feedback, 2026-12-02)**
- Full-screen (no face) shots of a wide plugin like Smooth Operator were "far too zoomed in". The face-split version
  (whole window ~970 px wide in the lower panel) looks fine.
- **Plugin shots are never static ("a bit bland", Dark Knight v2).** Frame them the J Sewell way
  (`_reference/creator-library/jsewellbeats/videos/testing-my-new-kit/analysis.md`: "plugin windows rotated about 5–10°
  and slowly rotate and push, like a handheld camera"): the subject (the curve/spectrum/meter that moves) centred,
  window tilted ~6° easing to ~2°, with a slow zoom in (1.0 → 1.16) on one shot and a slow zoom out on the next,
  tilting the opposite way. Full-screen plugin shots: tilt ~4° → 1° while panning across, push ~1.06.
- **Face panels (Dark Knight v3 feedback, 2026-12-03):** frame tighter on Jack and slowly pull out — start ~1.35x
  on his head and shoulders and ease out to ~1.1x over the shot (`facez` in build_dark.py), while the DAW panel below
  does its own tilted zoom. Keep the face + plugin split to ~1.5–2 s; he liked the movement but 2.6 s was too long.
- **Never two similar shots back to back** (e.g. full-screen Smooth Operator then face + Smooth Operator). Follow a plugin
  shot with a roll or the face over a different element. Don't cut back to an element already shown unless it's doing
  something new.
- In full screen, use the tallest crop the frame allows (h ~1025, toolbar + taskbar kept out), so the window fills the width
  with the arrangement and playhead around it, and pan slowly across the window to show all of it. No punch-ins or strong pushes
  on plugin shots (push <= 1.02).

**Footage from an older project file (Dark Knight, 2026-12-02)**
- Check the FL title bar (*.flp* name) on every recording. Takes recorded in an earlier save of the project often don't match
  the final beat (Dark Knight: the 'finish me.flp' chords/preset/one-shots never lined up; only the pluck's first 4 bars did).
  Say which takes are unusable and why before building.
- A piano roll where FL doesn't draw the playhead (Dark Knight 808 Dweller) can't be used; ask for a re-record.

**Macro / audio clips**
8. **Audio elements (sax, one-shots, drum loops, flute) are shown on the MACRO: the clip centred in frame, playhead
   riding it from its entry (incl. the fade-in) until the next element lands.** This is the macro use he likes. A
   wide tilted macro HOLD (~2-3 s) is the opener. If the clip sits at the screen edge / under the taskbar in one take,
   use another take where it is mid-screen.
9. Element-led story from frame one: each shot = the element that just entered.
   Let Go of U (Dec 2): he loved the wide macro opener *as the Serum pluck comes in* — when an element enters on the
   macro, cut to that element's MIDI right on its first note.

**Face / mixer / plugins**
10. **Face ALWAYS on top in splits** (shrink the face panel to ~640 px for a dense roll so notes stay above y 1500).
11. **Face + mixer split is disengaging**; mixer shots are static (no forced push-in) and short. Prefer a drum macro,
    the roll, or a plugin.
12. Plugin crops must be readable: logo + preset name + controls, never a name cut in half.
13. Plugin cutaways (Pigments / Serum / Smooth Operator / Soft Clipper) only from same-session synced footage; if
    there is none, say so and ask him to record it.

**Look & delivery**
14. **Transitions: NEVER the rainbow-band transition; avoid the prism leak.** Whips, zoom-blur and motion zooms are
    good; an exit rush is fine on the last shot.
15. No colour grading/filtering.
16. Deliver 1080x1920 / 30 fps, CRF 12 (~9-10 Mbps).

## Visual style

_(colors, typography, density, placement — populated by /feedback over time)_

- **NO colour grading / filtering from Claude, even when a reference creator grades** (2026-11-27, Mystery v3: "every
  time I've asked you to filter you make things too dark ... I'm happy to filter after"). Deliver his footage as shot
  (or as HE graded it, e.g. face_graded); he applies his own CapCut filter afterwards. His filter on Mystery was a subtle
  cool/teal cast at about the same brightness, not a darkening. Don't try to reproduce it by colour-matching: his look
  was his filter stacked on my grade (vignette + key light), so a colour transform can't rebuild it on clean footage.

## Pacing

_(scene length, cuts vs. transitions, breathing room — populated by /feedback over time)_

- Edits should "jump": crisp, fast cuts on the beat, aiming for about one visual event per second with short bursts on drops, like @jsewellbeats. Avoid holding one view longer than ~3 s unless it is the talking-head moment. (2026-10-19)

## Pacing & retention (from JAIL feedback, 2026-10-21)

- Retention matters most at the start: 3 changes in the first ~4 s. Example order: macro/arrangement shot → me + a "putting something in" recording → the first element (e.g. hats).
- Every DAW shot must visibly play in time: notes hit the playhead exactly when heard. When I'm placing notes, the whole pattern must be in frame so you see each note land. (2026-10-21)
- Avoid face-cam moments where I'm talking (mouth moving / speaking to someone). The track plays over the footage, so talking looks out of place. Prefer moments where I'm quietly working or nodding to the beat. (2026-10-22)
- Never use face-cam moments where I look into the lens or break the 4th wall. Only use moments where I'm working on the screen. (2026-10-21)
- Never letterbox a screen recording (no black bars). It must fill its panel. (2026-10-21)
- More dynamic movement like @jsewellbeats: camera tracking the playhead on tight piano-roll shots, tilted (5–10°) slowly rotating playlist shots, and a mix of horizontal whips, vertical whips, zoom-blur punches and hard cuts. All moves must carry motion blur. (2026-10-21)
- Plugin cutaways (Ozone, OTT, Soft Clipper) are welcome, but only from real screen recordings of me using them. (2026-10-21)
- When I send a colour-graded clip, the edit must look like my grade on my phone (watch for HDR/HLG iPhone files; tone-map, don't decode as SDR). (2026-10-23)
- Mixer shots are boring on their own: give them a zoom punch on bar downbeats (with zoom blur) plus a slow push.
- Occasional slow zoom in/out (~7%) on screen recordings and macro shots is good. Occasional, not every shot, and never the old constant pulse/drift.

## Instrument reels (2026-10-22)

- Different style from the DAW (J Sewell) edits: just me playing guitar/synth from several phone angles (wide room, hands close-up, side fretboard, front).
- The master track is the only audio. Each clip is synced to it using the clip's own audio, so it looks like I'm playing the track.
- Simple hard cuts on chord changes / phrase starts, no zooms, whips or motion effects, not choppy.
- Don't filter or colour grade instrument-reel footage; use it as shot. (2026-10-25)
- Long far-away shots (wide room / front, ≥2 s) get a subtle slow zoom in or out (~8%). Close-ups stay static. (2026-10-22)

## Captions

_(style, color, sync tightness, word-by-word vs. phrase chunks — populated by /feedback over time)_

- _no rules captured yet_

## Transitions

_(preferred / avoid — populated by /feedback over time)_

- Effects should be syncopated with my beats (on kicks, snares and off-beat hats), similar to @jsewellbeats. (2026-10-19)
- Calm it down: no pulse zooms, no drifting/unnatural zooms, no camera shake, no whip blur on cuts. Hold a steady crop per shot. Cuts about once per bar in drops (~1.3s), every 2 bars in breakdowns; fast flicking (~0.6s shots) felt jarring and disengaging. (2026-10-20, Fast Lane v3 feedback, worst around 0:11-0:18)
- Wants the v4 calm format plus a little dynamism: occasional shakes and velocity shifts (quick push-in punch with eased release) on strong kick / bass hits only, used sparingly "here and there" like @jsewellbeats, not on every hit. (2026-10-20, Fast Lane v4 feedback: "closest one so far")
- Face-cam must be zoomed out: face panel on top at ~40% of frame height, wide framing showing the room (like my Glide / Don't Tell Em edits and @jsewellbeats). Never full-frame face close-ups. When face + DAW share the frame, the DAW is the priority but I'm the brand. (2026-10-20)
- Motion like @jsewellbeats: hard cuts most of the time, a short sideways motion-blur whip (1 frame out, 2 frames in) on some cuts, and small sideways/vertical jolts with motion blur on strong kick/808 hits — not zoom punches. (2026-10-20, studied from his "Testing my new kit" reel)
- Jolts on kick/808 hits: only occasionally (big moments, not every second), and they MUST carry real motion blur along the direction of movement (multi-sample streak). A plain shift without blur looks bad. If it can't be done well, leave jolts out. (2026-10-21, replaces 'roughly once a second')
- J Sewell transitions should carry a bit of shake: after every moving transition (whip / zoom punch) the incoming shot settles with a short damped, motion-blurred shake (~7 frames). Never on hard cuts, and any cut within ~3.5 frames of a note hit stays a hard cut so the hit isn't smeared. (2026-10-25, GLOCK variants request)
- FAVOURITE FORMAT (CALI MAN edit C, 2026-10-26: "i love this variation... the transitions and styling is perfect"): drum-focused J Sewell edit. From the drop, back-to-back piano-roll shots of the 808s, claps/snares, hi-hats and kick (2-3 beats each, built around the notes the playhead actually hits), face split on top every 2-3 shots. Arrangement view only where no drum recording covers the music (intro, silent bar, breakdown); mixer / Soft Clipper / mastering shots rare or none. Whip / zoom transitions with the short motion-blurred settle shake, a drop zoom punch + soft flash, hard cuts on note hits. Default to this for DAW beat edits.
- Mixer and plugin cutaways (Dope Boy B feedback, 2026-10-27): the mixer shot must focus on the channels actually being used (meters moving: 808, kick, snare, clap, master), not a random stretch of strips. Plugin windows (Smooth Operator / mastering) must be fully and properly in view; use the split layout when the window is too wide for 9:16.
- Arrested re-edit feedback (2026-10-29): show an element's piano-roll MIDI rather than its arrangement clip (a clip near the bottom of the frame isn't central); arrangement/scratch shots must have a moving playhead that follows the audio, never a static frame; a "putting in" channel-rack shot frames the row being put in (e.g. the lazer zap), not the whole rack.
- Rack On Top (2026-10-31): edit C was his favourite of three. Drum-focused, cap face clip (GLOCK copy_99ED92DA), wide arrangement opening, bass/bongo rolls, hat rolls with both rows in frame, the 808 drop alternating the two 808 recordings, one mixer moment. Confirms the drum-focused format (CALI C/D) as the default.
- Packman (2026-11-01): not a fan of runs of arrangement (macro) shots, especially towards the end, and no shot that isn't focused on anything (an empty piano-roll grid). Before falling back on the arrangement view, reuse recordings whose pattern repeats in that section (verify every hit lines up), and keep the arrangement to a wide entry/exit shot.
- **His transition FX (2026-11-27, Mystery v3 → his CapCut edit: "these are the types of transitions I want")**:
  light/film overlays layered on top of the whips / zoom-blurs, not replacing them, about one per section change:
  (1) a warm yellow/orange light-leak burn with a red burnt rim (3–5 frames) on the drop; (2) a prism/RGB light leak
  with chromatic split, dust sparkle and a sliced-band glitch (~16 frames) on a cut into a drum roll; (3) vertical
  rainbow prism bands washing over the face split, then a warm flare → glow → white flash into the bar line (~16 frames);
  (4) a red circular film burn creeping in from the corner, then a red flood with ink blobs on the cut into the mixer
  (~17 frames); (5) a white flash, a red ring/dark disc burn, then a single white vertical light streak on the next bar.
  All sit in the top ~half of the frame and fade out before the lower notes (safe-zone readable). Rebuilt in
  tools/beat-edit/fx_overlays.py (deterministic, frame-indexed events).
- Outro: no fisheye/glitch finale on a frozen or face-only shot (Fast Lane v6 outro rejected). End clean on the bar line on a face + DAW shot so the reel loops. (2026-10-21, replaces the earlier "keep glitch finales" guess)
- Hook idea from @pandoraxx918: real social-proof notifications (big producers following / liking) stacked in the first second, repeated at the end to loop. Only ever real notifications. (2026-10-21)

## Audio

_(music vibe, voiceover style, SFX, mix — populated by /feedback over time)_

- Visuals are driven by my own beat: derive onset times and BPM from the actual track and place hits on them. Never sync to a fixed clock. (2026-10-19)
- Screen-recording footage must be genuinely time-synced to what is playing: the 808s, snares and hi-hats on screen land exactly when heard (like my Glide and Don't Tell Em edits). Use the DAW's own transport clock in the recording to align, never random cuts. (2026-10-19)

## Brand

_(logo treatment, hashtags, handles, brand-tokens overrides — populated by /feedback over time)_

- No on-screen text on beat edits: no @handle, no title card, no sample/instrument labels (KICK, SNARE...). My Glide / Don't Tell Em edits have none. (2026-10-19)

## Avoid

_(anti-patterns to never repeat — populated by /feedback over time)_

- Never build a beat edit without me (face-cam) in it. (2026-10-19)
- Never cut screen recordings together randomly or label them with text. (2026-10-19)
- Move (2026-11-02): when a roll recording starts with him putting notes in, don't use that stretch for a heard note. If the pattern repeats, use the follow-along part shifted by whole phrases instead. Don't follow the sample slices with yet another 808 roll: break that kind of run with an aesthetic cutaway (tight mixer on the active strips, Smooth Operator, Soft Clipper if recorded). He likes a 6 s opening of wide arrangement → split → tilted riser → 808 on the drop.
- No Competition D (2026-11-03): arrangement/melody "macro" splits where nothing visibly moves except a thin playhead read as boring. Prefer piano-roll shots of what's playing. When a long 808 shot is working (notes landing on the playhead), stay on it for the whole phrase rather than cutting away to another element. He liked the low-cut, long-hold edit style when the held shot is a roll with notes landing.
- Rack D/E (2026-11-03): never put two shots of the same MIDI back to back (e.g. hat roll, then the same hat roll in the split) — put a different element or a cutaway between. Watch for recordings that stop scrolling near their end (a frozen roll reads as "the midi pauses"); end the shot before it.
- Rack D v3 (2026-11-03): he notices when a plugin cutaway isn't in sync with the beat. Use plugin/mixer footage from the same session (synced) and avoid borrowed unsynced plugin clips. At the drop, hold on the 808 (follow view) for about 3 s before cutting. Zoom-punch transitions early in the edit can feel juddery; prefer a hard cut on a downbeat there.
- Rack D/E v5 (2026-11-04): never show him editing notes (deleting / re-adding / dragging) in a playback shot; find and skip those stretches. Phrase-reuse of a recording must be verified on the audio both ways (every heard note drawn, same pitch), not just "drawn notes have an onset" — he spots 808 notes that don't line up. No camera shake on the 808; keep it centred and steady.
- SO DOPE (2026-11-05): "far too much of the macro shot ... you haven't used any hi-hats, open hats, snaps or other MIDI". Arrangement (macro) shots are filler, not a format: at most ~3 short ones per edit, never back to back, only where no roll recording covers the bars. Use every element's piano roll he recorded (hats, snaps, perc, every 808 layer). His favourite parts of the footage were the Monarch 808, Horn 808 and Hood Trap 808 rolls. When a "putting in" recording ends with a clean playback page, that page counts as a playback recording. If the playlist shows the same clip in both sections, the roll can be reused a section later (pattern identity).
- SO DOPE v3 → v4 (2026-11-05): he called the roll-led cut with 3 short macro shots "close to how I want it", then sent Soft Clipper + Smooth Operator recordings to replace macro shots. Plugin cutaways recorded in the same session are the preferred filler where no roll covers the bars; macro only as one wide early shot.
- MERSEY (2026-11-09): "absolutely love these" (A/B: snare follow roll, OK vox pre-drop, bass/kick/808/perc/rim each on its hit, face every other shot, 2 short arrangement shots). Wants Soft Clipper + Smooth Operator in every edit; when the session has none, borrowing from a close-tempo session is OK as long as it looks synced. Liked the idea of a J Sewell blackout on a beat drop-out (first "oh okay" before the drop). Transitions: a couple with a small amount of motion and blur, nothing crazy; the current dynamic feel is right.
- FEAR (2026-11-13): v1 "categorically not a good edit, the snare elements are totally out of time". Cause: the hidden play line in smooth-follow piano rolls was drawn bars away from FL's real play position (the keyboard edge). Timing of every roll must be verified against FL's own cues (lit piano keys, overview marker, visible playhead), not inferred.
- FEAR v2 (2026-11-13): wants to SEE the interesting parts of a roll: multi-pitch snare rolls framed wide enough that every pitch is in view, and sharp (don't upscale a tiny crop). One row of tiny ticks (claps) = "nothing happening on screen": skip it. B looked better than A.
- OUTPUT RESOLUTION (2026-11-13, standing rule): every edit is delivered in Full HD 1080x1920. If the footage was filmed in 4K, deliver native 4K 2160x3840 (don't downscale). Never upscale non-4K footage.
- SCOUSE (2026-11-15, request): "start doing impact and movement like him [J Sewell] with some of his hits on the kick and 808, and the transitions have a small amount of whip / shake motion with blur". Supersedes the old "no shake on 808s" only as far as a CENTRED punch: on heavy kick/808 hits the DAW panel zoom-punches about its centre (radial blur, ~5% on 808 shots, ~8% elsewhere, ~6 frames); non-808 shots also get a tiny damped shake (~7 px) with motion blur; 808 shots never jolt sideways. Whips/zooms are followed by a small damped shake with blur. Awaiting his verdict on the amount.
- SCOUSE v1 (2026-11-15): liked overall and liked the transitions. Fixes asked for:
  - Arrangement opener must be zoomed in on the playhead area (bar 1 = riser), not the whole song.
  - Soft Clipper "a tad too much": once per edit. Smooth Operator crop "very zoomed in, didn't feel sincere": leave it out.
  - Use more of what he recorded: kick (bar-start hits), every clap pattern, etc.
  - More J Sewell impact, but not on every cut: about 1 cut in 5–6 gets bigger motion and blur on each kick / 808 / bass hit in sequence.
  - Renders Full HD for now (file size).
- DRUG FIT (2026-11-16, request):
  - Macro and mixer shots must get zoom and motion ("they are boring shots"): push, a settling tilt and a slow pan, plus the hit punches.
  - "Make sure you aren't making the mistakes from the last edit with misaligning certain parts." Every note hit a roll shows must be one the MASTER plays. Check the roll against the mp3, not only against the recording's own audio: the project can differ from the bounced mp3. For DRUG FIT, the project's claps at beats 7/23 are not in the mp3.
  - Every edit in a "putting in" recording must be found pixel-exactly and cut out (`df_editpx.py`).
- DRUG FIT v2 (2026-11-16): "a good one", with two fixes asked for:
  - Macro zooms must show the part of the arrangement that matches the bar being played: e.g. bars 7-10 with the clips stopping before bar 9 and the drop clips starting, names readable. A random static stretch is not enough.
  - The first mixer shot looked empty: frame the strips whose meters actually move in that bar. In no-808 bars that is master + snare + clap; measure the meters per strip first.
- DRUG FIT v2 → v3 (2026-11-16):
  - Shots he called irrelevant:
    - the clap roll: the clap pattern isn't in the bounced mp3, so it never belongs on screen;
    - static macro stretches, even when framed on the right bars: macro only when FL is actually playing;
    - 808 rolls shifted into another section (spinz / CTM shown in bar 15).
  - Use every recorded element on its real hits. He asked for the CTM 808 on both of its hits.
  - Don't lean on the mixer: B had 6 mixer shots, too many. Aim for at most 3–4, and say when it's the only footage covering a stretch.
- AIN'T GOT TIME (2026-11-21, sample edit, request): wide shots (macro, mixer) zoomed on the area that matters at that moment; keep retention; make the sample feel like it's being built up, showing each element as it comes in.
- AIN'T GOT TIME v1 → v2 (2026-11-21):
  - Too much camera movement. Too many shakes and impact punches (e.g. the chords drop, the flute). Zooming on the flute was overdone. "Shaky tracking" is OK occasionally, not all the time.
    - For sample / melodic edits: gentle push only, small shake after zoom transitions only, heavily smoothed playhead tracking, no impact bursts.
  - The element shots (rolls, plugin) are the edit. Macro and mixer are short transitional shots, not the main content.
  - Changes were too fast in places: hold shots ~1.5-2 bars.
  - A cut to the mixer in the first seconds right before he puts the bass note in was wrong. He WANTS the moment the note goes in shown there. An exception to "never show note editing" when it's a single note going in on the playhead in an opening roll shot.
- AIN'T GOT TIME v3 (2026-11-21): he prefers edit B (face over the bass hook, longer holds). Never use a recording where FL visibly lagged while recording (staggered / slow scrolling, e.g. the AGT Pigments chords roll). Check smooth-follow rolls for uneven scroll speed before using them. Use more of the recordings supplied (e.g. the Edison vocal-chop view).
- AIN'T GOT TIME v4 (2026-11-21):
  - Removed: the Edison vocal-chop shot (out of time, even as a still shot) and the flute recording (staggered and jagged, FL lag).
  - Macro / arrangement shots: he is "not usually keen", they don't look high quality. Default to none, or at most one, only when nothing else covers the bars.
- AIN'T GOT TIME v6 (2026-11-21):
  - ShaperBox only in the split, never full-screen close (too zoomed).
  - New re-recordings are in:
    - chords re-done, smooth and synced (pattern mode, shifted to song bar 9);
    - the counter-melody put-in, notes drawn ahead of the playhead kept, as he asked;
    - the smoother macro, as one split transitional shot before bar 9.
  - The Edison flute was left out again: transport stopped, Edison plays the raw 116 BPM sample on its own.
- AIN'T GOT TIME v6 (2026-11-21): "These are really good" — the approved sample-edit template.
  - Calm camera: one punch-in on the drop, a whip into the main melodic reveal, hard cuts elsewhere, no shakes.
  - Element rolls lead.
  - One mixer shot plus one split macro as in-betweens.
  - ShaperBox and plugins in the split.
  - End on the face.
- SOMETHING2SAY (2026-11-23, request): J Sewell-modified sample edit, 0:00–0:31. One outfit only (denim jacket,
  IMG_9918), no irrelevant mixer/macro shots, everything on time. Delivered A/B at 0:00–0:30.7 (bar 19 = loop
  point): rolls lead, the vocal-chop playlist + ShaperBox carry bar 11 onward, no mixer, no macro.
- SOMETHING2SAY v1 → v2 (2026-11-23): "the edit is ok". Prefers A (wide intro hook → drop on the bass roll).
  - The intro before the sample drops was "a bit close" on both. Show the playlist intro wide: the whole track area
    (h 950, ~535 px full / 920 px split), a barely-there push, no tilt.
  - He missed the Pigments preset (and "other things"): use every plugin/preset recording he sends. Put the preset
    shot on a chord so its on-screen keys light, next to the chords roll.
- SOMETHING2SAY v3 (2026-11-23): he asked for a different face take, "the beige sweatshirt hoodie" = IMG_9921
  (cream hoodie, no cap; usable 2.3–32.4 s, the first 2 s are headphones going on). Rotate the new face takes
  between edits rather than always using the same one.
- SOMETHING2SAY v4 (2026-11-23): IMG_9921 hoodie take was "way too zoomed in on me". Its 800 px panel already uses the
  full clip width, so that take can't be widened: prefer the wide takes (IMG_9931 desk shot, IMG_9927) or the denim
  IMG_9918 for the face split.
  - Expression: the furrowed static stare at the monitor reads as "troubleshooting a crash". Pick face windows where
    his eyes are closed / he's nodding / feeling the sound (those "work great"). Hand-label eyes-closed stretches
    per take (9918: 3.5-4.3, 6.9-8.1, 14.5-15.1, 18.1-19.9, 22.5-24.5 s) and feed those to FACE_SEGS first.
- SOMETHING2SAY v5 (2026-11-23): not sold on the desk-angle (IMG_9931) or the new close takes for this one; back to
  the usual cap face clip (face_pac.mp4) for now. The new face takes are still to be tried on future edits.
- SOMETHING2SAY v6 (2026-11-24): Jack wants the desk take IMG_9931 (cream hoodie, far from camera) as the J Sewell
  face shot, **cropped in so he's in it with the screen below** (and "absolutely loves it" as the segmented-edit
  top panel too). The file is portrait 1800x3200 stored rotated; crop x 50–1642, y 333–3163 (of 1800x3200) to
  1080x1920 and show panel y 192–992 (FACE=desk). That keeps the side monitor (unrelated footage) out. Usable
  10.3–27.6 s (blue desk LED before that).
- SOMETHING2SAY v7 (2026-11-24): "you're using the wrong parts". Face shots must be him **looking at his laptop
  screen**: never playing the keys/synth, never turned to the side desktop monitor. Hand-label every face take for
  gaze before use. IMG_9931 has only ~6.5 s of laptop looks (0.0–4.65, 11.45–12.95); v7 cuts a face clip from just
  those at 0.8x (60 fps source, still smooth), keeps face shots ~1.7 s, and reuses only far-apart stretches.
  - An iPhone Photos crop doesn't survive sharing (IMG_9931_2 arrived byte-identical to the original): ask him to
    export / "Save as new clip" or send a screenshot of the framing.
- SOMETHING2SAY v8 (2026-11-24): Jack colour-graded his own desk face take ("use this one"): a wider desk angle
  (copy_A506CD77…mov, 1080x1920 HLG, 27.8 s). Keep HIS grade (convert HLG→BT.709 only; still never grade his
  footage ourselves). Laptop looks: 0–2.3, 8.8–13.1, 14.8–27.7 (2.5–8.5 turned to the side monitor; 13.3–14.7
  head down). Crop x 206–978, y 300–1672 → 1080x1920, panel y 330–1130 (FACE=graded). ~19 s of usable footage, so
  the approved v2/v3 plan runs with full-length face shots, no slow-down, no reuse.
- **SOMETHING2SAY A v8 APPROVED (2026-11-24): "Yep this is great".** Template for sample edits: wide intro playlist
  hook, drop on the 808 roll with one punch-in, rolls framed on the whole grid, the Pigments preset on a chord,
  a whip into the vocal entry, ending on ShaperBox in the split. Face = his graded desk take, laptop looks only.
- SOMETHING2SAY v9/v10 (2026-11-24): "continue the shot at 0:02, don't do the split" -> intro = one full-screen shot to
  the drop. 0:08-0:10 counter-melody split "a bit irrelevant", wants something more captivating with motion -> the
  animated Pigments preset (moving visual + lit keys) there; sparse single-note rolls (counter) and arps that rest at
  phrase ends (Serum) don't hold a 2 s split.
- AIN'T GOT TIME variations (2026-11-24): Jack re-cut edit B in CapCut with his own accents (flash on the mixer cut,
  paper/tape collage, strobe + light-streak whiteout into the drop, B&W -> red-duotone flickers) and asked for
  variations with "a different look, maybe a bit of segment style". Delivered:
  - B + FX (`tools/beat-edit/fx_agt.py`): his accent types baked onto edit B's cuts (no paper collage: a CapCut asset).
  - SEGMENTED (`tools/segmented-edit/seg_agt.py`): face on top, stacked in-sync strips below (bass page + arrangement in
    bars 1-8; ShaperBox -> chords / bass / arrangement from the drop), warm flash on the drop, no text. Awaiting feedback.
- DRUG FIT SEGMENTED (2026-11-24, request): "3 layers and follow along stuff and then me at the top". He chose the
  full 0:00-0:21 with 2 layers after the drop (no clean 3rd roll for bars 9-16). Delivered: bars 1-8 = snare
  (follow-along crop) / open hats going in on the playhead / Spinz 808 going in; strobe on the last beat; warm drop
  flash; mixer meters take the strip area, the 808 main roll slides in riding the playhead in its clean stretches
  (beats 37.5-43.8, 56.3-64), his note redraw kept off screen. Face = face_pac. `tools/segmented-edit/seg_df.py`.
  - v2: "just do 2 layers": the open-hat and Spinz strips looked like the same 808 duplicated (one C5 note on an
    empty row each). Segmented strips must look clearly different from each other; two single-row one-note
    patterns stacked read as a duplicate. Bars 1-8 now = snare + Spinz 808.
  - v3: he LOVED the 808 roll strip sliding in above the mixer at 0:12 ("keep that in"): once a strip enters, keep
    it, don't go back to a mixer-only view. Add J Sewell motion to the segmented style: a slow push on every strip,
    a zoom-blur punch transition into the drop (the main change), and a 1.5 s slow zoom out on the intro.
  - v3 "This is perfect". v4 asks: an impact start (fast motion-blurred zoom out, not a slow one), and an FX outro:
    0:18 onwards was "disengaging" (too still). Added a sway + push, zoom bumps on downbeats, film-burn flash
    transitions on bars 15/16, and a burn swell into the loop. For still stretches he'll give timestamps: fix them with
    transitions that keep attention, in the edit's aesthetic.
- REALLY I'M THE PLUG (2026-11-24, request): mainly J Sewell, a small segmented section in one of two edits, first 16 s
  (bars 1-8, 0:15.36), Full HD, quick shots of the new kit (Nocturnal Hours bundle in the browser). Delivered A (J Sewell:
  hit -> whip into the bell -> sax -> kit -> punch into bar 5 -> preset -> bell -> drop coming) and B (bars 1-4 segmented:
  face + bell page / sax / hits->arrangement strips, then J Sewell from bar 5). Both with the impact start. Awaiting feedback.
- REALLY I'M THE PLUG A/B (2026-11-24): "Love both of these edits". Then C = the second half, bars 9-16
  (0:15.36-0:30.72), VARIANT=C. Bell only in bars 13-14 (its pitches match bars 5-6, r 0.98; bars 9-12 don't),
  counter-melody (Serum 2) from bar 15 with a whip, one mixer shot framed on the 10 moving strips. Awaiting feedback.
- MYSTERY (2026-11-27, request): edit from ~0:19 where the new bassline comes in; show the bass notes going in + drums,
  in the style of J Sewell's "808s having a whole conversation", plus his moody face grade on Jack. Grade approved
  "somewhat good" with a request: a bit more light on the frame-left side of his face (his right, where his lamp is)
  -> sewell_grade.grade + key_light(amt 0.3). Delivered bars 16-33 (0:18.95-0:40.42). Sparse drum rolls (kick ~2 bars,
  claps ~820 px apart) only in the wide split panel, never a narrow full-screen crop.
  - v2: "the lighting of me is a bit dark in comparison to the screen recording, needs to blend and be brighter" ->
    lighter grade (exposure -16%, vignette floor 0.55, softer S-curve): face median L ~145 vs ~75 before. Keep the
    face panel roughly as bright as the DAW content under it; the J Sewell mood comes from the tint + key light.
  - v3 feedback: (1) never cut away while he's putting notes in (0:14-0:16 bass end-notes were cut by a mixer shot)
    -> hold the "putting in" moment to its last note, in the wide split; (2) **SAFE ZONES on every shot**: notes must sit
    above the IG caption/button zone (bottom ~420 px) - full shots: note centre ~46% of the frame; splits: ~32% of the
    DAW panel (scripted check: <25% of note pixels below y 1520); (3) show drum fills/rolls where they happen (clap
    roll where the hats end); (4) a macro shot over ~1.5 s "feels disengaging": one bar max, then a different framing;
    (5) more J Sewell motion: whip / zoom-blur transitions on every section change (7 in a 21 s edit).
  - v4 (2026-11-27): his CapCut pass on v3 added light-leak / prism / film-burn / flash transitions and a subtle filter,
    and he said he's happy to filter himself → v4 = v3 shot plan, FACE=graded (his own take, no grade from me; top
    panel L 103 vs 84 in v3), and his 5 transition looks rebuilt with fx_overlays.py on the frames he used.
  - v5 request: "on that last shot let's have a dynamic zoom into the midi notes with a bit of motion blur following it
    and then an exit transition" -> fin_outro_zoom.py: punch-in on the last bar downbeat (1 -> 2.15x in 9 frames, face
    panel pushed out the top, notes landing at ~46% height), slow push riding the playhead, then a 10-frame exit rush
    (zoom to 5x, heavy zoom blur, chromatic split, warm-white flash) that loops into the opening impact zoom-out. Blur
    samples scale with movement (~1 per 6 px, up to 48) or the streak shows steps. Overrides the old "clean cut ending"
    rule when he asks for an exit transition.
  - v6 request: (1) at 0:04 don't cut to the hi-hats: "leave the previous clip going because it's me putting the bass
    in" -> **never cut away from a putting-notes-in shot for a new element's entry**; (2) replace the 0:10-0:11 second
    macro with the bass notes going in; (3) "that same zoom" on both bass shots. Section 2's bass entry (beats 33-36) is
    note-for-note the end of section 1 (r=0.999 in 25-600 Hz) -> BASSEND page shifted back 8 bars; the bar line after it
    doesn't match, so that shot starts ON the bass entry and leaves on the exit rush. The note zoom is now his standard
    move for bass/MIDI-going-in shots (fin_zooms.py: punch on a downbeat, ride the playhead, optional exit rush).
- IN THE DARK cookup (2026-11-30): first "cookup" edit — one 35-min OBS take of the whole session (2.35 GB, split on his
  laptop to get past the upload limit) + the finished sample. He wants "parts where I'm putting in relevant parts and
  syncing up with the sample". Bars 1-12 (0:00-0:17.8), screen only (his choice). Shots: Dark Bass (Pigments) GUI on
  the two bass hits, the flute-chop slicer pattern, the Pigments stabs incl. the copy-paste into bar 3, note zoom +
  exit rush at the end. Pipeline: tools/cookup-edit/.
  - v1 feedback (rejected): (1) 0:00 a tight crop of the Dark Bass plugin "no one can intelligibly tell what this is"
    -> frame plugins wide enough to read (logo + preset name + controls); (2) the prism-leak transition at 0:02-0:03
    "unnecessary, don't like it" (motion zooms are fine); (3) **the RAINBOW-BAND transition is awful: never use it
    again**; (4) Pigments-stab footage was out of time and irrelevant. Root cause: picked by eye + clock alone.
    **Rule: before using any cookup footage, correlate that run's own recorded audio with the master at the same
    pattern position (tools/cookup-edit/runmatch.py); only use runs that match (bass r>=0.9 here). Early drafts /
    patterns he later changed are NOT the sample.**
  - v2: bass from the 21:39 take (r=0.97): bar-1 notes, the bar-5 notes pasted in at bar 3 and played on the second
    hit with the note zoom; Dark Bass GUI framed wide; chops (1-bar putting-in passes + final 4-bar pattern, the ones
    he didn't flag); ending note zoom on the chop rows + exit rush. No prism / rainbow.
  - v2 feedback: 0:03-0:05 (playhead travelling toward notes that only hit at 0:06) "completely irrelevant" ->
    **never fill bars with a roll where nothing is hit; show the notes only from the bar they play.** v3: those bars
    are a slow push into the Dark Bass visualiser (moving fire, same take as the bass roll, in time), then the bass
    roll cuts in on the bar-5 hit with the note zoom. Plugin crops must never cut a preset name in half.
  - v3 feedback: 0:04-0:06 "go to a mixer track or different shot ... not very visually engaging" (2 bars of the
    same Pigments visualiser is too long) -> v4: bar 3 visualiser, bar 4 = master Smooth Operator (live spectrum +
    curve + logo, mixer strips below) from the 30:12 song-mode playback, audio-verified (bass r 0.91). One plugin
    look per bar max; prefer mixer/master plugin cutaways with moving analysers over static synth GUIs.
  - v4 verdict: "good to 0:11, then it gets boring, but I can use this" (usable, delivered). 0:11.9-0:17.8 was ONE
    4-bar hold of the same chop roll (only motion: zoom + exit). **Never hold one roll for 4 bars in a 12-bar reel;
    keep cutting ~every bar right to the end (roll -> plugin/mixer -> roll), save the long hold for a drop.**
- Future edit idea he sent (2026-11-30): @hanzbeats-style — dark warm-lit close-ups of hands on keys (landscape on
  black) cut on the beat with a white audio-reactive particle ring on pure black between shots. Needs him filmed
  playing in low warm light.
- FREQUENCIES (2026-12-01, 173 BPM Cm, J Sewell edit, bars 21-36 = 0:27.75-0:50.05, screen only): 10 song-mode takes
  with his per-file notes (macro = start + filler only; one-chord Serum MIDI; Serum 2 lead; sax; "various sounds,
  perfect fill clip"; putting in the Serum 2 lead "use for specific notes"; mixed drums; Serum 2 drop chords;
  ShaperBox; mixer). Macro used twice (open + push into the drop). Pipeline: tools/beat-edit/frequencies/.
  - v1 feedback: cut the sax audio-clip shot, go straight from the lead to the mixer; 0:19 the MIDI "isn't correctly
    aligned" — the drop roll sat at its page end (playhead on the last notes, empty page to the right). **Check every
    roll shot for page ends: if the notes run out before the crop edge, re-source the same notes from an earlier bar
    (here bar 35 <- bar 31, note overlap 0.85-0.96 at the hit line).** v2 also: 0.7 s macro opener (was 1.4 s), short
    zoom punches on the bar-23/25/27/29 downbeats, sax gone (mixer holds 2 bars), whips rebalanced.
  - v2 feedback: the drop roll shot "isn't correct" (smooth-follow roll with the play line AT the keyboard edge and no
    visible playhead: notes slid into the keys, toolbar + velocity lanes in frame) -> **for a play-at-the-edge roll keep
    a strip of the keyboard in frame (keys light as notes play), crop out toolbar/velocity.** "Not very captivating" +
    start a few seconds earlier -> start bar 19 (0:25.0); recordings began at bar 21 and bars 13-20 are a different
    section, so he's recording bars 19-36: hats/drum MIDI rolls, Serum 2 GUI, a face cam for a drop split.
    **Ask for footage that covers the requested window BEFORE building if the takes start late.**
  - He then said "just get the edit done" (don't wait for new footage) -> v3: start bar 19; bars 19-20 = face split
    over the mixer, then macro (both borrowed from bars 21-22: filler, no notes, flagged to him); drop = full-screen
    drop roll with the keyboard strip (crop ends above the velocity lollipops, y<=940), face split over the drop
    meters on bars 30.5-31 and 34.5-35; waveform shots (fill clip, mixed drums) cut; ends on ShaperBox + exit rush.
    Split DAW panels can't hold a full-height dense roll inside the safe zone -> put the face over mixer/plugin, not
    over a tall roll.
  - v3 feedback (Dec 2) -> v4 final: (1) **open on the tilted macro/arrangement shot and HOLD it (~2.8 s)** so the
    intro breathes; bring the 0:13+ element-led storytelling to the start (each shot = the element that just entered).
    (2) **The blue playhead must be visible in every roll frame**: fixed crops lost it while the playhead was still
    travelling in from the page start -> crops now follow the measured playhead path (incl. the run-in). (3) The
    melody roll in a split WITH him (roll on top, face below); **no push-in on mixer shots** (static); the mixer +
    face split later, not at the start. (4) Plugin cutaways (Pigments / Serum / Smooth Operator / Soft Clipper) when
    the footage has them - none in this batch (only a channel-rack glimpse). (5) Always deliver full 1080x1920 at
    high quality (CRF 12, ~10 Mbps).
  - v4 feedback -> v5: **face ALWAYS on top in splits** (he rejected roll-top / face-bottom); when a new audio element
    enters (sax at 0:05) show it on the MACRO following the playhead over that clip (incl. its fade-in), until the
    next element lands; **face + mixer split is disengaging** -> replaced with the drums-macro take (Drums mixed clip
    playing in time) at 0:16 and 0:19.4. Face panel 640 px for a dense roll so its lowest row stays above y 1500.
  - v5 feedback -> v6: the end section (bars 34-36) = the "Trypticon at Night" PRO-800 one-shot as the MAIN focus,
    centred, playhead riding it (same treatment as the sax); the drop-roll note zoom there was "irrelevant".
    **When an audio one-shot / sample enters, frame THAT clip centred in the macro (not at the screen edge); if the
    take has it under the taskbar, use another take where it sits mid-screen.**

