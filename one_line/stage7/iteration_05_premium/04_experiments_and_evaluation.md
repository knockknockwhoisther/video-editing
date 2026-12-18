# ONE LINE: Iteration 5, part 04: experiments, comparisons and honest evaluation

**What everything is built on:**
- The Iteration 4 approved state: `thr=RAMP, cnt=SETTLE, s7sep=PUNCH, s7rel=INK, chase=ARC`.
- No edit, timing, camera, music or logo artwork was changed.
- The Phase 3 master (`06c4e8b4…`) and the 2C mix (`09690bf2…`) are verified unchanged.

**Disclosure:** I cannot watch video or hear sound. Every judgement below comes from full-resolution frames, 1:1 crops, strips and pixel measurements. Your viewing decides.

## Where to look

| File | What |
|---|---|
| `experiments/ONE_LINE_IT5_AB_REEL_it4_then_experiment_1080x1920.mp4` | For each experiment, Iteration 4 approved, then the experiment. Order: P1, P2, P3, P4, P5. |
| `experiments/<P*>/<P*>_TRIPTYCH_1620x960.mp4` | Phase 3, Iteration 4 and the experiment side by side, with 2C audio |
| `experiments/<P*>/<P*>_EXPERIMENT_1080x1920.mp4` · `_IT4_APPROVED_` · `_PHASE3_` | Full-resolution windows for A/B toggling |
| `experiments/<P*>/<P*>_crops_1to1.jpg` · `_strip.jpg` | Pixel-level and over-time comparisons |
| `experiments/comparison_report.json` | Mean pixel difference against Iteration 4 and Phase 3 |
| Iteration 4 production master | `../iteration_04_visual/production/ONE_LINE_IT4_VISUAL_1080x1920.mp4` (all five approved switches; 10 verify frames bit-identical) |

## The experiments

These are five treatments. Four are materially different in kind: light, line-light, physical prints, letterpress. P5 uses P4's letterpress technique on a different world.

| # | Window | Kind | Switch / script | Creative intent | Result from frames | Cost |
|---|---|---|---|---|---|---|
| **P1 THROTTLE lit stage** | 13.83–17.53 s (f415–525) | Lighting: key light, floor pool, cast and contact shadows | `stage=LIT` in `film7/typeworld.py` | Turn the black void into a photographed stage (Porsche "Encounter", Lexus type environments) | **The strongest change in the iteration.** Long raking shadows of the letters cross a lit floor; the letters now stand *on* something. Mean change vs IT4 up to 22.6/255. **Costs:** the floor reflection is largely washed out, and at about 14.6–14.9 s the near letter's shadow sweeps past the lens as a large, ambiguous dark shape (f440 crop). The floor turns warm grey, which shifts the "black world" toward a lit studio. That may or may not be what you want. | 111 frames, 1052 s at 4 processes (9.5 s/frame; X1 alone was 8.7). About **+9% render**. |
| **P2 line-as-light** | Same window | Interaction: the red line lights the floor and letter faces | `stage=LIT,lline=ON` | The hero element acts on the world (ManvsMachine, Honda "Cog") | **Weak.** It reads as a faint pink wash on the floor and letter faces. It differs from P1 by only about 0.5/255 on average. It does not yet read as *light*; it reads as tint. To succeed it needs real falloff and specular response, which this renderer lacks. **Not recommended in this form.** | 111 frames, 989 s (≈P1) |
| **P3 S7 cut prints** | 20.60–22.10 s (f618–662) | Material: depth-scaled drop shadows on a backing sheet, bright cut-paper bevel | `s7print=ON` in `film7/cut7.py` | Pieces become physical cut card (Saul Bass, *Anatomy of a Murder*) | **Correct but small.** In the last ~0.5 s (f640–650) the logo pieces cast soft shadows offset by depth and get a white cut edge. It reads as cut card. Before that it is nearly invisible over the dark footage (mean change ≤ 1.1/255). A refinement, not a transformation. | 45 frames, 496 s (11 s/frame) |
| **P4 S8 letterpress end card** | 21.83–25.0 s (f655–749) | Material plus light: deboss, raking light that swings, one sheen pass, paper fibre | `scripts/letterpress_post.py S8` (post pass on the masters) | The longest-held frame becomes a printed object (Polestar ink, restraint) | **Clearly more premium.** The mark gains tactile relief and the light moves slowly across it. **Issues:** the "ONE LINE." slate reads heavy and slightly smeared; and **⚠ it lights the MotoGP logo** (artwork unchanged, but an effect is applied), which needs your brand approval. | 95 frames, 45 s on 1 process (~0.5 s/frame) |
| **P5 opening printed page** | 0–5.03 s (f0–150) | Material: ink deboss with a rim highlight | `scripts/letterpress_post.py OPEN` | The editorial page becomes printed stock | **Subtle.** It shows as a thin light rim around the ink and a slight lift of the letters. It is noticeable at 1:1, but on a phone it may barely register. It fades out before the DROP. | 151 frames, 67 s (~0.45 s/frame) |

## Honest evaluation (1–10)

- The Iteration 4 column is my calibration to your 7.7 rating of the film, not an independent measurement.
- Experiment columns score only the window each one changes, as it would affect the whole film.
- Technical completion scores nothing.

| Criterion | IT4 approved | +P1 | +P2 (on P1) | +P3 | +P4 | +P5 | All recommended (P1+P3+P4+P5) |
|---|---|---|---|---|---|---|---|
| Premiumness | 7.0 | 7.8 | 7.7 | 7.2 | 7.7 | 7.2 | **8.2** |
| Eye candy | 6.5 | 7.3 | 7.3 | 6.7 | 7.0 | 6.5 | **7.6** |
| Art direction | 7.5 | 7.9 | 7.6 | 7.7 | 7.9 | 7.7 | **8.2** |
| Motion design | 7.5 | 7.5 | 7.5 | 7.5 | 7.7 | 7.5 | 7.7 |
| Composition | 7.5 | 7.8 | 7.7 | 7.6 | 7.6 | 7.5 | 7.9 |
| Transitions | 7.0 | 7.0 | 7.0 | 7.0 | 7.0 | 7.0 | 7.0 |
| Originality | 7.5 | 7.6 | 7.7 | 7.7 | 7.6 | 7.6 | 7.8 |
| **Overall impact** | **7.7** | 8.0 | 7.9 | 7.8 | 8.0 | 7.8 | **≈8.2–8.3** |

### What this does not fix (so the scores stay honest)
- **Transitions are unchanged (7.0).** None of the experiments touch them. The object-driven SEAM_67 transition in `03_sequence_treatment.md` is the largest remaining lever, and it is untested.
- **Eye candy is still under 8.** Light and material make the film look more *expensive*, but they don't add new *memorable moments*. That needs the interaction proposals: the line scoring the paper, the Corridor lit by the line, the O-frame becoming the first cut. Those are rendering-heavy and edit-adjacent.
- **The Corridor and the FOLD are unaddressed.** They remain the weakest sequences.
- **The renderer has no real lighting model.** Every lighting effect here is hand-placed: projected shadows, painted pools, post deboss. P2 failed mainly because of this.

## Recommendation (for your review; nothing is applied to the master)
1. **P1: adopt,** after two fixes: restore the floor reflection over the pool, and shorten the near-letter shadow at 14.6–14.9 s.
2. **P4: adopt** if you approve lighting the logo; otherwise apply it to the paper and slate only. Also reduce the slate relief.
3. **P3: adopt.** It is cheap and correct, but small.
4. **P5: optional.** It is consistent with P4 but subtle.
5. **P2: reject in this form.**

Stopping here for your review.
