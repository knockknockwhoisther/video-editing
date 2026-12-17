# ONE LINE: Stage 5 (full production) and Stage 6 (quality review)

**Final file:** `final/one_line_superbike_final.mp4`.

**Timeline:** the 25 s timeline and the EDL are the approved Stage 4 ones (`stage4/ONE_LINE_stage4_EDL.md`). The changes below are revisions within those sequences. No timing, seam or music-sync point moved.

**Preserved, untouched:**
- `source/`, `previous_edit/`, `concepts/`, `prototypes/`, `scripts/`
- the Stage 3 experiments
- all Stage 4 previews, stills, mix and EDL
- `stage4/code_snapshot/`: the Stage 4 versions of every `film/*.py` file that was changed for Stage 5. The Stage 4 code itself remains as it was.

## What changed after the Stage 4 review

| # | Where | Problem in Stage 4 | Change | Evidence |
|---|---|---|---|---|
| 1 | S5 13.1–14.1 | THROTTLE read sideways for about a second, the slowest moment in the film | The overhead is shortened: the swoop starts 0.2 s earlier, at 13.90. The camera rolls −6° to −14°, so the word runs diagonally across the frame | `stage4/stills/s5_fixes.jpg` |
| 2 | S5–S6 14.9–16.8 | Footage on every letter face turned the word into texture | Alternate letters keep paper faces: **T R T L** stay white, **H O T E** carry footage. The word reads in the tracking shot, and the rhythm alternates | same |
| 3 | S2–S3 | The top of the frame was empty paper and the figures were small | The chase camera is higher (y −280) and looks 1500 units ahead instead of 1700, so it pitches down more. Figures are 25 % larger | same |
| 4 | S4 10.2–10.8 | The S-bend was busy | Roll is 0.6× the heading change instead of 0.95×. The corridor shutter is 0.35 instead of 0.5 after the portal | same |
| 5 | S7 21.7–21.9 | The convergence left pink ghost lines | Convergence is eased in and out over 3.28–3.56 (δ) instead of an expo-in landing, with 11 samples and a 0.35 shutter | `stage4/stills/conv.jpg` |
| 6 | S1 (found in Stage 6) | The tracked line ran along the red kerb and was hard to separate from it | FIG. 1's reds are muted (keep 0.25): on the opening page, the line is the only red | `stage5/stills/s1_red.jpg` |
| 7 | S3 → S4 sound (found in Stage 6) | The 300 ms music hole before the portal was filled by riser, reverse impact and engine, so it wasn't heard as an interruption | Riser and engine end at P − 0.30. Inside the hole only a faint suction whoosh (−19 dB) remains, about 30 dB below the surrounding mix. Then the portal hits | RMS scan below |

## Stage 6 review: the whole film

I watched the film as a review render at half resolution (`stage5/review/one_line_review_v1.mp4`, 750 frames), then as the final render.

The checks:
- a strip at every 0.4 s (`stage5/qa/*_strip.jpg`);
- a frame-to-frame difference scan of all 750 frames (`stage5/qa/*_jumps.png`);
- frame-by-frame inspection of the flagged frames and the seams;
- loudness over time.

**Jump scan:** no unexplained discontinuity. The largest frame-to-frame changes are all intended events, and none exceeds 2.8× its local median:
- the visor hole opening (9.60–9.63);
- the split (12.40);
- the hero-shot push and the 18.926 matched frame;
- the sweep (19.40).

| Area | Judgement |
|---|---|
| Creative consistency | One red, one line and one camera throughout. Each world has its own palette logic: paper (A, D), black (B, C). |
| Camera movement | It never cuts. Every world change is carried by the move: tilt, portal, crest, counter, pivot. |
| Transitions | Four world changes, none generic: a composite through the visor, a coordinate hand-off, a matched frame and a pivot. No dissolves, glitches or zoom-cuts. |
| Typography | It is architecture, not captions: ONE / LINE / TRAJECTORY are the page and floor, THROTTLE is the space, ONE LINE. is the sign-off. The mono furniture is factual (timecodes, playback speed, the measured 62.2°). |
| Compositing | Footage lives on planes in every world (photographs, walls, window, letter faces, shards), lit by the same grade. |
| Animation | Hinges, sweeps and fills on beats and sixteenths. Motion blur is sub-frame and scaled per section. |
| Sound | It is synced throughout: the drop, the portal hole, letter latches, the counter crack, the lock. The music cuts dead on the lock, and the end card decays into silence. |
| Timing | The drop (4.884), portal (b16), crest (b21), counter (b28.5) and lock (b36) are exact by construction. |
| Final logo reveal | The line becomes the mark. The supplied logo is used as supplied, aligned only from the camera's final viewpoint (the shards are on four depths), then the wordmark lifts on the music cut. |

## Remaining limitations (accepted, not hidden)

- The source is 640×268. Every footage plane is an upscale, and the full-frame hero shot (S6–S7) is soft. No detail has been invented.
- The S2 and S3 floor shots share a look for about 4 s. S3 is told apart by its deceleration and the visor tracking, not by a new visual world.
- The S1 opening (0–3.2 s) is deliberately quiet: the song's intro, with measurements on the beats.
- **I could not listen to the mix.** It has been checked by measurement only: integrated loudness, true peak, short-term and momentary curves, and RMS around the hole.
- All copy stays inside the brief. ONE LINE, TRAJECTORY and THROTTLE are display words, plus factual mono furniture. No specifications and no performance claims.

## Final file: verified measurements

`final/one_line_superbike_final.mp4`, 47.1 MB. Measured with ffprobe and ffmpeg ebur128 on the delivered file:

| Spec | Required | Measured |
|---|---|---|
| Duration | exactly 25 s | 25.000 s video, 25.000 s audio, **750 frames** |
| Resolution / aspect | 1080 × 1920, 9:16 | 1080 × 1920, square pixels |
| Frame rate | 30 fps | 30/1, constant |
| Codec | H.264, High profile | h264 High, level 5.0, yuv420p, BT.709 tagged |
| Rate control | CRF 16, max 20 Mbps | CRF 16 with maxrate 19M and a 2M buffer. **The highest bitrate in any sliding 1-second window is 18.3 Mbps**; the file average is 14.8 Mbps |
| Audio | AAC 256 kbps | AAC-LC, 256 kbps, 48 kHz stereo |
| Loudness | (house) −14 LUFS, safe true peak | −14.0 LUFS integrated, −1.8 dBTP |

**Why the encoder maxrate is 19M rather than 20M.** The first encode used `-maxrate 20M -bufsize 40M`. Film grain drives CRF 16 into the cap for the whole film, so it averaged 20.6 Mbps, and a 20M/20M buffer still peaked at 23.3 Mbps in single seconds.
- I chose 19M/2M so the file *measures* under 20 Mbps in every second, not just encodes with a 20M setting.
- The quality cost against the lossless master is small: SSIM 0.977 against 0.980 for the uncapped-buffer encode.

**Render:** 15 lossless chunks (libx264rgb, CRF 0), concatenated and encoded once with the master mix. Intermediates are in `stage5/chunks/`.

**QA files:** `stage5/qa/`:
- `final_strip.jpg`: the whole film at 0.4 s intervals;
- `final_jumps.png`: the frame-to-frame scan of all 750 frames;
- `final_frames.jpg`: four full-resolution frames.
