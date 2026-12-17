# Iteration 2C: critical evaluation and quality assessment

These are my assessments, made from the rendered films (frames, contact sheets, measured motion). **The creative verdict is yours.** I cannot hear the mix.

## 0. The deliverable, verified

| Check | Result |
|---|---|
| File | `renders/ONE_LINE_2C_1080x1920.mp4` (78.8 MB) |
| Video | H.264 High, **1080×1920, 30 fps, 750 frames, 25.000 s**, rendered at full resolution (scale 1.0, no upscaling) |
| Audio | AAC 320k, 48 kHz stereo, 25.000 s, from `sound/one_line_2c_mix.wav` |
| Decode | clean (`ffmpeg -v error` reports nothing) |
| Black frames (> 50 ms) | none |
| Frozen stretches (> 0.5 s) | none (the S8 hold keeps a 3 % push and live grain) |
| Loudness | −14.0 LUFS integrated, LRA 5.1 LU. True peak −1.9 dBTP in the WAV and −1.5 dBTP after AAC encoding: inside the usual −1 dBTP delivery limit, but 0.5 dB over my own −2 target. |
| Sync | every sound event is placed from the same code and clock as the picture (`sound/one_line_2c_mix_events.json`). Six cuts, release, lock and exit land within 9 ms of a detected onset. |
| Previous work | `final/one_line_superbike_final.mp4` intact (47,052,349 bytes); stage 5 and iterations 01/02/02B untouched; 2B re-rendered from a frozen copy for comparison. |

## 1. Sequence by sequence against 2B

### THE FOLD

**Noticeable? Yes, but modestly.**

**Better:**

- The giant cropped ONE no longer sits at the bottom of the hang. ONE sinks back into its slot (E, N, O), which is a nice rhyme with the opening.
- The lateral truck creates real parallax: LINE. crosses the frame while the far wall stays put.
- The red line now enters on a diagonal from the lower left. The cards land centre-right at 6.4–6.7.

**Not better, or a cost:**

- The truck is front-loaded (most of its travel is 5.2–5.7). After 5.7 the framing converges on 2B's, so a still at 6.0 looks almost the same as 2B.
- LINE. still crosses out of frame large at 6.2–6.5. That's in motion now, a foreground wipe, but it is still a big crop.
- The truck's early phase overlaps the drop whip: **S2 peak flow 203 px/frame vs 189 in 2B.** The most violent moment of the film got slightly more violent, which was not the intent.
- My first truck rendered correctly but was invisible beside 2B. I caught that in the contact sheet, tripled it and re-rendered before delivery.

### TIME RELIEF

**Noticeable? Yes. This is the clearest improvement of the iteration.**

**Better:**

- The arc is gone.
- At 13.03–13.20 the red line visibly walks down the staircase: a right angle at every riser and tread, riding the slats as they show their different moments. Line, slats and camera finally share one geometry.
- It lands between the flat T and H and turns onto the underline.
- The STAIR vs FRAME comparison in motion (C3) made the choice easy.

**Weak:**

- During the whip (13.27) the stepped line smears into a zigzag that reads like a heartbeat trace for two or three frames.
- The red staircase that outlives the slats is barely seen, because the camera is already turning away.

### S7 CUT

**Noticeable? Yes. The cutting itself is substantially better.**

**Better:**

- Six cuts, each with a distinct job, phrased in pairs with a held breath before the release. They read as deliberate strokes, not slashes.
- The lift / hover / drop of the blade (with its shadow on the image) makes each cut physical.
- The reveal frame (20.57: the mark lit inside the dimmed race image, framed by the four incisions) is the best frame in S7.
- The spine now contracts cleanly onto the lock (2B's line-length pop at d 3.56 is gone).
- Measured: S7 mean 16 / max 52 px/frame (2B 19 / 79), and 12 near-still frames: the stillnesses exist.

**Still weak:**

- **The separation, 20.9–21.3, is the least resolved stretch of the film.**
  - Once the four pieces turn to footage cards at different depths, they read as photo tiles, not as pieces of the mark.
  - D, at depth 3500, is tiny and detached.
  - Pale remnant slivers flash as they fall.
- The brief asked for the four pieces to be "visually distinct and recognisable". They are distinct, but they are only recognisable once the ink fills.

This is where I would put the next round of work: keep the pieces black-edged (or ink them first, footage second), and compress the depth spread.

### The final three seconds (ONE STROKE, restrained)

**Noticeable? Yes.**

- 2B ended with crop marks, registration targets and a figure number arriving one after another, then a static hold.
- 2C ends with one gesture: the line lifts the wordmark, settles as the hairline, holds in stillness under a slow push, and leaves the frame.
- The animated plate version (A) was built, rendered and compared (C2). It was rejected because the red plate frames the logo like a template, crowds the ™, and competes with the red wordmark.

**Open question for you:**

- Restraint vs an underdeveloped ending. I believe R is restraint, because the line's exit completes the film's idea.
- But the last 1.5 s are nearly static (S8 measures 0 px/frame at p90; the push is about 0.3 px/frame). Whether that reads as confident or as waiting is your call.

### Sound

**Built, re-timed and measured; not heard.**

- 2B shipped the Stage 5 mix, which was not re-timed to the 2B picture. 2C's mix follows the 2C picture:
  - the inverse of the TIME RELIEF warp;
  - the fold, the truck and the steps;
  - six cut events (drop, contact, lift);
  - the release, the separation and the room tone under the hold.
- Details: `sound/sound_design_plan.md`. Do not consider the sound design finished until someone has listened.

## 2. Pacing audit (measured on the three rendered films; `motion_sections_2c.md`, `comparison_frames/motion_curves_2c.png`)

p90 optical flow, px/frame at 1080 wide, mean / max:

| Section | Original | 2B | 2C |
|---|---|---|---|
| S1 page | 13 / 158 | 16 / 161 | 15 / 153 |
| S2 fold + chase | 58 / 130 | 45 / 189 | 47 / 203 |
| S3 visor | 22 / 103 | 35 / 120 | 35 / 120 |
| S4 corridor | 51 / 116 | 49 / 102 | 49 / 102 |
| TIME RELIEF | 32 / 140 | 33 / 118 | 38 / 114 |
| S5 word | 29 / 79 | 30 / 63 | 30 / 74 |
| S6 counter | 31 / 127 | 36 / 123 | 36 / 123 |
| S7 cut | 121 / 397 | 19 / 79 | **16 / 52** |
| S8 lock | 0 / 0 | 0 / 1 | 0 / 0 |

(2B was rendered at half resolution for this comparison. In dark sections its grain measures slightly lower, so small 2B/2C differences in S5–S6 are not meaningful.)

**Reading:**

- **High-energy moments:** the drop whip (about 5.0 s) is the single most violent moment, and it is now slightly more so. Everything after it is lower.
- **Deliberate pauses:**
  - S1's settled page (0–4.2 s);
  - the TIME RELIEF dip (12.5–12.8);
  - the underline landing (13.9);
  - S7's held breaths (new);
  - the S8 hold.
- **Not changed in 2C:** 7–18 s is one continuous medium-energy flow (20–60 px/frame), with no true rest between the portal and the counter except the TIME RELIEF dip. I did not add pauses there only to smooth the chart, but it is the next pacing question.
- **The shape of the film is now:** a quiet page → one violent drop → sustained travel → a slow, phrased cut → stillness.
  - The climax (S7) carries less motion than the corridor. Its intensity comes from the cuts' precision and the sound, not from speed.
  - I think that is right for this film's idea (one line, exact).
  - But if you want the ending to hit harder, the lever is S7's release, not more movement in S8.

## 3. Critical evaluation (what is still ordinary, unfinished or over-complicated)

- **Unfinished:** the S7 separation (section 1). It is the one place where 2C is not clearly better than 2B.
- **Over-complicated:** the paper slivers and kerf lines that persist through the release in S7. They add noise at the moment that should be the cleanest.
- **Ordinary:** the THE FOLD hang after 5.8 s. It is now well composed, but it is still a wide, slow, centred view of a rising wall; the truck's energy is spent before the wall finishes rising.
- **Compositing:** the TIME RELIEF stair line and the slats are well integrated (the line sits on the slat faces with the right occlusion). The white remnant slivers in S7 read as artefacts rather than as paper.
- **Art direction:** the palette discipline holds throughout (paper, black, one red). The ONE STROKE slate is the cleanest end card of any version.
- **Camera:**
  - TIME RELIEF and S7's orbit are now intentional.
  - The fold truck is intentional, but too fast at the start: it should be spread over the whole rise, 5.3–6.5.

## 4. Quality assessment (my opinion, out of 10; not the gate)

The 2B evaluation gave only one overall estimate (≈ 7.8, for the 2B passages it rendered). The per-area 2B column below is **my retrospective estimate, made now** while comparing the two full films side by side; it is not quoted from the 2B document.

| Area | 2B (retrospective) | 2C | Change |
|---|---|---|---|
| THE FOLD | 6.5 | 7 | +0.5: ONE removed; parallax exists but front-loaded |
| TIME RELIEF | 6 | 8 | +2: the line and the staircase share one geometry |
| S7 CUT: cuts | 7 | 8.5 | +1.5: six phrased, physical strokes |
| S7 CUT: separation and pieces | 6.5 | 6.5 | 0: distinct but not recognisable until inked |
| Final three seconds | 6.5 | 8 | +1.5: one gesture, the line completes |
| Sound | 5 (not re-timed) | 6.5 (re-timed, unheard) | can only be judged by listening |

**Whole film:**

- 2B: ≈ 7.8 in the 2B document, for its rendered passages.
- 2C: **≈ 8.1** for the complete 25 s film.
- 2C is noticeably more precise in four places, unchanged in its middle, and one stretch (the S7 separation) is still unresolved.

**Is 2C substantially better than 2B as a film?**

- In TIME RELIEF, the S7 cuts and the ending: yes, visibly.
- In the fold: somewhat.
- In the S7 separation and the 7–18 s pacing: no.

I do not consider the project finished. Your review decides.
