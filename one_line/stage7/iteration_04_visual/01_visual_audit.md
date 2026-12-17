# ONE LINE — Iteration 4 · 01 · Visual audit of the approved Phase 3 film

**Baseline:** `phase3_camera/renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4` (MD5 `06c4e8b4…`, unchanged), and its 750 PNG masters.

**Method disclosure (read first).** I cannot watch video. "Watching the film repeatedly" was done in three ways:

1. **Section contact sheets.** Every 3rd frame of every section was laid out in time order (`audit/sheet_*.jpg`).
2. **Full-resolution frames** were inspected at the moments the sheets flagged.
3. **Per-frame measurements** were taken by `scripts/audit_sheets.py` and written to `audit/film_metrics.json` and `audit/section_metrics.json`. They cover:
   - luminance, contrast and red coverage;
   - edge density;
   - optical-flow speed, plus its variation over time (sd/mean). A low sd/mean means the motion runs at one constant speed, which tends to read as mechanical.

Judgements about how something *feels* are inferences from those sources. Your viewing overrules them.

## Section measurements (Phase 3 baseline)

| Section | Time (s) | Luma | Contrast | Red % | Edges | Flow mean (px/frame) | Flow sd / mean |
|---|---|---|---|---|---|---|---|
| Opening + DROP | 0–4.88 | .63 | .33 | 0.45 | .074 | 7.3 | 1.72 |
| THE FOLD | 4.88–7.30 | .85 | .17 | 0.45 | .031 | 15.2 | 1.09 |
| Chase + PORTAL | 7.30–9.77 | .76 | .18 | 1.35 | .025 | 24.2 | 1.06 |
| Corridor | 9.77–12.30 | .09 | .09 | 2.54 | .029 | 16.6 | **0.29** |
| TIME RELIEF | 12.30–13.95 | .12 | .14 | 3.26 | .050 | 15.4 | 0.64 |
| THROTTLE | 13.95–17.40 | .15 | .21 | 1.03 | .029 | 15.1 | 0.59 |
| Counter | 17.40–19.23 | .30 | .24 | 3.14 | .082 | 15.7 | **0.33** |
| S7 THE CUT | 19.23–21.98 | .62 | .20 | 1.92 | .057 | 9.4 | 0.65 |
| S8 LOCK | 21.98–25.00 | .87 | .20 | 1.89 | .019 | 0.3 | — |

## What already works (do not change)

- **The line as the protagonist.** It runs continuously through all four worlds. It is the film's idea, and it reads in every section.
- **Palette discipline.** Paper, black and one red. Red covers only 0.45–3.3% of the frame in any section, so it never cheapens.
- **The DROP and the paper world's editorial layer.** The FIG. callouts, crop marks and mono captions give the opening a specific, credible voice: a study, not an ad.
- **TIME RELIEF.** The slats and the staircase line are the film's most original image.
- **The THROTTLE letterforms.** Extruded type carrying footage in its faces, with the floor reflection, is a real piece of dimensional typography.
- **The S7 concept.** Six cuts sculpt the mark out of the race image. The idea is strong; the problems below are about execution.
- **The S8 lock.** It is restrained and the logo is untouched. Its stillness is earned.

## The 10 most important visual weaknesses (ranked by impact on the viewer)

| # | Weakness | Where | Evidence | Impact | Potential improvement | Experiment |
|---|---|---|---|---|---|---|
| 1 | **The S7 release turns to grey mud.** As each cut falls, the cut-off region is dimmed *toward paper*. By the release, the frame is a 60%-grey washed-out photo with a grey mark inside it. | 20.0–21.3 | f610–f630: luma about .62, and the darkest values lift to mid-grey. The climax has the lowest local contrast of any image moment. | **High.** The film's payoff image (the mark appearing) has no punch. The paper's arrival is not a change of light, just a fade. | Lose the charge *into ink*. The surround goes dark, the mark stays lit inside it, and the paper arrives as light when the pieces fall. | **X3** |
| 2 | **No separation between COUNTER and S7.** The same footage, crop, grade and framing continue on both sides of 19.23. The first strike is the only change. | 18.9–19.6 | f570 and f577 are nearly the same image (sheet 07 → 08). | **High.** The last chapter starts without a visual event. S7 reads as a continuation of the counter, not a new act. You asked specifically about this. | A hard change of state on the first cut: a punch-in about the blade's contact point, and a snap to a harder print contrast, both settling over the first strikes. | **X2** |
| 3 | **THROTTLE 14.9–17.4 runs at one speed.** A long, even-paced track along the standing letters. The letters' springs are the only rhythm. | 13.95–17.40 | Flow sd/mean 0.59. The camera keys are evenly spaced (15.15 / 16.10 / 16.80 / 17.40). | **High.** This is the "visual energy between 14 and 17.4 s" you flagged. It has neither acceleration nor stillness, so the push into the counter isn't earned. | Re-time the same path: a whip along the letters, a near stop at the O (the footage in the counter gets a beat of stillness), then a push into the counter. | **X1** |
| 4 | **The COUNTER creeps.** After passing through the O, the camera spends about 1.3 s slowly approaching the framed hero. | 17.40–18.93 | Flow sd/mean 0.33, the second most uniform motion in the film. The black border is visible until about 18.7. | **Med–High.** It is neither motion nor stillness. It also flattens the run-up to S7. | Arrive in about 0.55 s, then hold the camera still while the footage plays on in slow motion: a breath before the cut. | **X5** |
| 5 | **The CHASE ends in a slide.** The SPEED plate and FIG. 10 are framed frontally and centred, stacked like a presentation slide. | 8.3–9.5 | f267: two parallel planes facing the lens, low contrast (.18), centred. | **Medium.** It is the one moment where the paper world looks like a template. | An off-axis approach: arc out, lens lower, lean in. The planes slide against each other in depth and square up only for the portal. | **X4** |
| 6 | **The CORRIDOR is a conveyor.** The camera moves at constant speed past evenly spaced panels. | 9.8–12.3 | Flow sd/mean **0.29**, the lowest in the film. | Medium. Reads mechanically animated. | A beat-keyed speed ramp, and irregular panel spacing so the eye has places to rest. | Not tested (see "Not chosen") |
| 7 | **The FOLD floor is empty and flat.** The cards are tiny in the distance, the floor is a uniform white, the rising wall is mid-grey, and the cards appear to float. | 5.4–6.6 | Contrast .17. The cards cover under 4% of the frame at f177. | Medium. It reads as procedural rather than physical. | The real fix is compositional: a closer camera or larger cards, so contact and scale read. | **Tried and rejected**: denser contact shadows (see below) |
| 8 | **Letters smear unreadably as the camera passes through the word.** | 14.6–14.9, 15.3–15.6 | f436–f445 smear. f465 reads as a garbled "ROTTZ". | Medium–low. A few frames of mush in the film's most typographic moment. | Shorten the through-word pass (X1 partly does), or bias the path away from the letter edges. | Partly addressed by X1 |
| 9 | **The opening page is static for about 3 s.** The layout builds by accumulation (flow 7.3, the lowest of the moving sections). | 1.0–4.0 | Sheet 01. | Low–medium. Restraint before the drop is right. The risk is that it reads as a still. | One deliberate, very slow push or rack toward FIG. 1, ending on the drop. | Not tested |
| 10 | **The S8 slate hierarchy is weak on a phone.** "ONE LINE." is small, and "A SPECULATIVE FILM" is microscopic at phone size. | 22.0–25.0 | f740: "ONE LINE." is 62 px tall (3.2% of frame height) against a 480 px logo. | Low. The lock itself works. Only the type's scale relationship is weak. | Increase the slate's scale or weight slightly; the logo stays untouched. | Not tested (an approved element: needs your approval first) |

## Sequence by sequence

| Sequence | What works | What is underdeveloped | What would make it more sophisticated | Techniques | Worth the render time? |
|---|---|---|---|---|---|
| Opening + DROP 0–4.88 | Editorial voice; the tracked contact patch; the line's first stroke | 1.0–4.0 is nearly static | One slow camera intention toward the drop | Slow push or rack, motivated by the line | Low priority. About 146 paper frames at roughly 30 s each. Only if time allows. |
| THE FOLD 4.88–7.30 | The page folding up into a wall is a strong idea; the lateral truck | Empty floor, tiny cards, flat light | Scale and contact: cards that stand *on* something, closer to the lens | Re-composition; light falloff | Yes, but it is a composition change (approval needed). Shadows alone don't help. |
| Chase + PORTAL 7.30–9.77 | The whip-past cards (7.3–8.2); the portal into the visor | 8.3–9.5 framed like a slide | Off-axis parallax, squaring up only for the portal | Camera arc, lens height, lean | **Yes**: 54 frames, about 15 min (X4). |
| Corridor 9.77–12.30 | The dark world after paper; the red line on black | A constant-speed conveyor | Acceleration and rest points | Speed ramp, irregular spacing | Maybe. 76 frames, heavy motion blur. Next round. |
| TIME RELIEF 12.30–13.95 | The film's most original image | — | Leave it | — | No. Don't touch. |
| THROTTLE 13.95–17.40 | Dimensional type, footage in the faces, reflections | Even pace; smear through the word | Whip, stillness, push | Re-timing the camera on the reel clock | **Yes**: 111 frames, about 30 min (X1). |
| Counter 17.40–19.23 | The line rising into the hero | Creeping approach; no stillness | Arrive, then hold | Camera re-time; hold | **Yes**: 63 frames (X5). |
| S7 THE CUT 19.23–21.98 | Six-cut concept; blade shadow; kerfs | No separation at the start; grey release | A change of state at the start; ink instead of grey | Punch-in, contrast snap; ink dimming | **Yes**: 36 + 67 frames (X2, X3). |
| S8 LOCK 21.98–25.00 | Restraint; the untouched logo; the one-stroke slate | Slate scale on a phone | A small type-scale adjustment | Typography | Cheap (S8 frames render fast), but it changes an approved element: ask first. |

## The five experiments chosen (detail in `02_experiments_comparison.md`)

| ID | Opportunity | Switch (`S7V=…`) | Frames rendered |
|---|---|---|---|
| X1 | THROTTLE: whip, stillness at the O, push | `thr=RAMP` | 415–525 |
| X2 | S6→S7: a hard punch-in and contrast snap on the first cut | `s7sep=PUNCH` | 565–600 |
| X3 | S7 release: charge lost into ink, not grey | `s7rel=INK` | 584–650 |
| X4 | CHASE: off-axis approach to SPEED and FIG. 10 | `chase=ARC` | 240–293 |
| X5 | COUNTER: arrive, then hold still | `cnt=SETTLE` | 518–580 |

Each experiment is a new value of a treatment switch, and the defaults are unchanged. Re-rendering frame 622 with no switches set reproduced the approved master **bit-exactly** (max pixel difference 0), so the baseline is untouched and reproducible.

### Not chosen, and why

- **FOLD contact shadows (tried).** Denser long shadows plus a tight occlusion strip under each card. It was rendered at f177 and the difference was not visible at the fold's camera distance: the cards are too small in frame. It was removed rather than presented, per "do not confuse adding complexity with improving quality". The real fix is compositional and needs your approval.
- **CORRIDOR speed ramp.** Plausible, but it would only be the second camera re-time in this round (X1 already tests the idea). Better tested after you've judged X1.
- **Opening push / S8 slate.** Lower impact, or an approved element.
