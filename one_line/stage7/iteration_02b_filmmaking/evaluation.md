# Iteration 2B — Evaluation against Iteration 2

Under the quality-gate principle, this compares the **rendered output** against Iteration 2. The question is whether each difference is noticeable to a viewer, not whether a task was done.

**What I compared:**

| Area | Iteration 2 | Iteration 2B |
|---|---|---|
| Fold through crest | `SELECTED_4.9-13.6` | `SELECTED_2B_4.9-13.8` |
| S7 | `shard_C` | `s7_CUT`, `s7proto_DRAW`, `s7proto_RAISE` |

The side-by-side grids are `G1_fold`, `G2_corridor_crest` and `G3_S7`, in `renders/*_grid.mp4`, with frame sheets in `comparison_frames/`.

**Limits of this evaluation:**

- I cannot hear sound, so sound is not evaluated. The picture changes the mix (the ramp in TIME RELIEF, the new S7 events), and the mix has not followed.
- My scores are an opinion and are not the gate. You judge the renders.

---

## 1. Is the improvement noticeable?

| Area | Noticeable vs It2? | What a viewer sees differently |
|---|---|---|
| **S7** | **Yes, strongly.** The largest change in the film. | It2: red lines, paper cards and shadows that do not explain themselves. 2B: the line *cuts* the race image, the mark lights up inside the race, the rest falls away, the last cut stays as the line. It is a story with cause and effect, readable on first viewing. |
| **THE FOLD** | **Yes.** | It2: an already-folded wall far in the haze. 2B: a page you watch stand up, which the camera cranes toward and then dives under. The SPEED word is no longer the subject; the plate is. |
| **TIME RELIEF** | **Yes, but brief.** | The staircase is now held (0.28× at the bottom of the ramp) and glided past, so the slats read as separate moments. Total hold is about 0.4 s of reel time; it registers, but only just. |
| **Corridor** | **Subtle.** | The red is narrower and tied to the head of the line. A viewer will feel less red wash rather than notice a change. |
| **Crest double line** | **Yes (a fix).** | One line rides the steps. |
| **Paper shadows** | **Subtle (a fix).** | No more hard wedges. |

---

## 2. Critical evaluation

### Composition and art direction

**Strong:**

- **The S7 reveal frame** (reel ≈ 20.45): the black-and-red race image washed to paper, with four lit pieces of it forming the mark and one red cut. This is the most "designed" frame in the film so far.
- The fold at reel 6.3–6.6: the type and cards in the foreground, and a ruled wall standing up behind them.

**Weak:**

- **The fold.** Before the crane, the hang (≈ 5.4–5.8) has a cropped, giant "ONE" filling the bottom third. It is cluttered and not intentional-looking. The crane now removes it sooner, but the first half-second of the hang is still the weakest composition in the passage.
- **TIME RELIEF.** At 13.0–13.15 the main line leaps over the staircase in an arch (the window's "over the top" path). Under the glide it reads as a loose red curve laid across the slats rather than a deliberate stroke. It is the most unresolved image in this iteration.
- **S7 CUT, cut flurry** (0.9–1.9 s after the seam). Twelve cuts in about a second are a rhythm, not twelve legible events. That is energetic and acceptable, but it is not yet *precise*. A more confident version would be fewer and larger cuts with a beat of stillness between them.

### Camera choreography

**THE FOLD:**

- **Better:** a real move with structure (rise, hang, push and tilt-up, dive) instead of a cut path.
- **Still weak:** the hang begins almost static. The fix should be a slow lateral drift during the hang, so that parallax between the foreground type and the rising wall starts immediately.

**TIME RELIEF:**

- **Better:** the ramp and glide create a relationship with the staircase.
- **Still weak:** the catch-up (2.06×) followed by the dive into the type world is abrupt. It is meant to be, but it would land better on a downbeat, which I cannot verify without hearing it.

**S7:**

- The camera is now mostly still while the cutting happens. That is correct: the line is the actor.
- The orbit starts only after the debris clears, so the camera discovers the four prints in depth.
- This is the most intentional camera in the film.

### Motion and transitions

- **S6 → S7 is now genuinely continuous.** The arriving line becomes the first cut.
- The fall in S7 went through three rounds. The first was an explosion crossing the lens; it is now a staggered wave of washed-out debris.
- See section 5 for the measured motion review.

### Compositing

- **S7 off-cut dimming** is done through the footage's own colour filter. The first attempt used an overlay that separated in depth sorting, which made pieces flash to full contrast as they fell. That is fixed.
- **Fold sheet:** the far-layer blur is now relaxed while the page rises. This was the real reason the fold read as faint grey lines; the haze was not.
- **Remaining:** thin sliver off-cuts in S7, and a hairline at an extruded print edge during the orbit, visible for a few frames.

### Sound (not evaluated, but flagged)

- **TIME RELIEF:** the picture ramps; the music does not.
- **S7:** the cut events have no sound.

Both need a listening pass before anything is called final.

---

## 3. Anything ordinary, generic, unfinished or over-complicated

| Item | Problem |
|---|---|
| DRAW prototype | Generic (a pen-plotter logo trace). Rejected for that reason, not on technical grounds. |
| RAISE prototype | Interesting but over-complicated for what it says, and the line's role is only timing. Rejected. |
| S7 cut flurry | Busy; may be over-complicated. Candidate for simplification in the next round (about six decisive cuts instead of 12). |
| Arched line over the staircase (TIME RELIEF) | Unfinished. |
| Start of the fold hang | Ordinary composition. |

---

## 4. Scores (opinion only; not a gate)

| Version | Estimate |
|---|---|
| v1 (final film) | 6.5 |
| Iteration 1 | ≈ 7.0 |
| Iteration 2 | ≈ 7.3 |
| **Iteration 2B, the passages rendered here** | **≈ 7.8** |

The jump comes mostly from S7 and the fold. It is not at 8.5. The gap is the precision items above, the untouched first 4.8 s and last 3 s of camera work, and sound that has not been re-cut to the new picture.

---

## 5. Film-wide motion review

`motion_review.py` measures optical flow on frame pairs sampled every 0.25 s across the whole reel, for the current code and for the v1 film. The chart is `comparison_frames/motion_curves.png`.

Findings: `motion_findings.md`. In short: the drop whip (≈150 px/frame) is the film's biggest motion and is inherited from v1; 7–13 s barely breathes; the seams are smooth (S6|7 is continuous); S7 is now the calmest action section; S8 measures as a still frame.

---

## 6. Recommended next steps (not started; awaiting your review)

1. **S7:** simplify the cut flurry to fewer, decisive cuts with micro-holds, and design the cut sounds.
2. **TIME RELIEF:** replace the arched "over" line with the line stepping up the staircase slat by slat.
3. **THE FOLD:** add a lateral drift at the start of the hang, and recompose so the giant cropped "ONE" is not in frame.
4. **Sound:** re-cut the mix to the ramp and the S7 events, which needs a person listening.
5. **Then:** a full-film review render, only with your approval.
