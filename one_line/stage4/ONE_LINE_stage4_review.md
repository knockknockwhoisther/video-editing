# ONE LINE: Stage 4 review (self-critique)

**Deliverables:**
- `ONE_LINE_stage4_EDL.md`: per-sequence specification with all 10 fields, seams and copy list.
- `ONE_LINE_stage4_contact_sheet.jpg`: frames grabbed from the rendered previews.
- `previews/S1–S8_*.mp4`: 540×960, 30 fps, each with its slice of the one master mix.
- `one_line_stage4_mix.wav`: 25.0 s, −13.9 LUFS, −1.9 dBTP.
- `stills/`: the seam checks.

**Code:** `one_line/film/`, with `tl.py` holding the timeline. Nothing from earlier stages was modified or overwritten. The Stage 3 experiment scripts are imported, not edited.

## Verified

- **Coverage:**
  - The eight sequences run 0 → 25.000 s on one clock.
  - The previews hold 746 frames. Each sequence floors its own frame count, so every sequence boundary loses less than one frame (under 33 ms).
  - The final render will run on one global grid of 750 frames, so no gap exists in the film itself.
- **Seams:**
  - The four world changes were checked frame by frame.
  - S4→S5 had a real jump: the camera started at full speed from rest. It now starts with zero velocity, and the floor grid's draw order was fixed.
  - S6→S7 had a pop: C's line was a perspective wedge with floor grid lines across the footage, while D started with a flat line and no grid. The grid now fades out, and D starts with the same wedge and relaxes it.
  - Evidence: `stills/seam45.jpg` and `stills/seam67.jpg`.
- **S2 figures:**
  - Previously the camera flew through the figures.
  - They now stand 380 units clear of the line, and the chase threads between them.
  - The LINE hinge is a clean blur, not stepped ghosts.
- **Music lock:**
  - The drop (4.884), the portal (b16), the crest (b21) and the lock (b36, the music cut) are exact by construction.
  - D's clock is beat-locked, not time-scaled.

## Weak points (to fix in Stage 5 unless you say otherwise)

1. **S5, 13.2–14.1: THROTTLE is read sideways for about a second.**
   - The overhead view sets the word as a vertical spine, which matches TRAJECTORY in S1. But it is the longest near-static moment in the film, and it reads bottom-to-top.
   - Fix: start the swoop about 0.3 s earlier, and roll the overhead camera about 15° so the word feels less like a rotated title.
2. **S5–S6, the low tracking shot (14.9–16.4): the word stops being legible.**
   - Footage faces plus extrusion turn the letters into texture.
   - Fix: keep paper-white faces on alternate letters, or delay the footage faces until each letter has passed the camera.
3. **S2/S3, 6.3–8.4: the top 45 % of the frame is empty paper.**
   - The horizon sits too high and the figures are small at the vanishing point.
   - Fix: lower the camera pitch about 4°, or raise the figures.
4. **S4, 10.2–10.8: the S-bend is busy.**
   - Roll plus wall blur makes the corridor hard to read for about 0.5 s.
   - Fix: roll from 0.95 to about 0.6 × the heading change, and drop to 4 motion-blur samples on the walls.
5. **S7, 21.75–21.9: the convergence leaves pink ghost lines.**
   - Eight fast lines with 7-sample motion blur.
   - Fix: shorten the shutter on that beat.
6. **Source resolution:** the hero shot filling the frame (S6–S7) is a large upscale of a 268-pixel-tall source, and it looks soft. This is the accepted limitation. The grade and grain help, and no detail has been invented.
7. **Sound:**
   - Loudness and true peak are measured; the mix has not been reviewed by ear by me.
   - The accents are synthesised; the engine beds come from the source footage's own audio.
   - The density in S4 (wall whooshes) and S5 (letter pings) may be too much. Please listen with that in mind.

## Decisions for you

- **Copy:**
  - Only THROTTLE is used, not FULL THROTTLE.
  - SPEED and PRECISION are not used as display words. SPEED appears only in the mono caption "% SPEED", meaning the footage's playback speed.
  - ONE LINE. closes the film.
  - Instrument Serif Italic is unused. If you want one serif moment, the best place is a single word over the S3 deceleration.
- **End card:** the static card holds about 1.7 s (23.3–25.0), with "A SPECULATIVE FILM" in mono, which I recommend keeping. The supplied logo is used as supplied.
- **Stage 5:** a full-resolution render of the one continuous 25 s film to `final/one_line_superbike_final.mp4`, with the fixes above. I estimate it at about 1.5 h of rendering.
