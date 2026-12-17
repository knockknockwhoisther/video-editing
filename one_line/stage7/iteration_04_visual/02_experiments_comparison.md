# ONE LINE — Iteration 4 · 02 · Five visual experiments vs the Phase 3 baseline

**Disclosure.** I cannot watch video. The assessments below come from:

- full-resolution frame strips;
- 1:1 crops;
- the mean pixel difference against the baseline masters.

They describe *what changed* and whether it is visible in stills. Whether each change *feels* better in motion is your call.

**Untouched:**

- the Phase 3 baseline (`06c4e8b4…`);
- the 2C mix (`09690bf2…`);
- the edit, sequence boundaries, music and timing.

Every experiment is a new switch value, so the defaults are unchanged. A re-render with no switches set reproduces the master exactly (max pixel difference 0).

## What to watch

| File | Purpose |
|---|---|
| `experiments/ONE_LINE_IT4_EXPERIMENTS_AB_REEL_baseline_then_experiment_1080x1920.mp4` | All five, each as *baseline window, then experiment window*, with the 2C audio (22.1 s) |
| `experiments/X?_*/X?_*_SIDE_BY_SIDE_2160x1920.mp4` | Baseline \| experiment, full resolution, frame-locked |
| `experiments/X?_*/X?_*_EXPERIMENT_1080x1920.mp4` and `…_BASELINE_1080x1920.mp4` | Toggle between the two at full resolution |
| `experiments/X?_*/X?_*_crops_1to1.jpg` and `…_strip.jpg` | 1:1 pixel crops; every 3rd frame |

## The five

| | Experiment | Window | What changed (code) | What is visible | My honest read |
|---|---|---|---|---|---|
| **X1** | THROTTLE: whip, stillness at the O, push (`thr=RAMP`) | 13.83–17.53 | `typeworld.thr_ramp`: the same camera path, re-timed by a speed profile that integrates to the original 3.5 s. End points and end speeds are unchanged. | The track along the letters runs faster (15.1–15.8, with more blur). The camera nearly stops on the O with its footage for about 1 s (15.9–16.9) while the red line sweeps in underneath. Then it pushes into the counter. | **Clearly noticeable.** It directly answers the "energy 14–17.4" concern: acceleration, a held beat, then a push. Risk: the whip adds blur at 15.3–15.4. The through-word smear at 14.5–14.8 is unchanged. |
| **X5** | COUNTER: arrive, then hold still (`cnt=SETTLE`) | 17.27–19.37 | `typeworld.cnt_settle`: the last 1.6 s of the approach is taken in 0.55 s. The camera then holds while the hero footage plays on in slow motion. | The hero is full-frame by about 17.9 instead of creeping until about 18.7. From there to the first cut, the image is a still camera on moving footage. | **Noticeable.** It changes the counter from a creep to stillness before S7. The hero is cropped a little tighter (the helmet top) for longer. Pairs naturally with X1 and X2. |
| **X2** | S6→S7: a punch-in on the first cut (`s7sep=PUNCH`) | 18.83–20.03 | `cut7.items`: on the first strike (19.231) the image punches to 1.16× about the blade's contact point and springs back, and contrast snaps from 1.18 to 1.48, holding for 0.3 s and easing back over 19.53–20.33. `mark.frame` keeps the cut frame from blurring across the cut. | f577 is visibly tighter and darker than f575. By f583 it is close to the baseline again. | **Visible but modest.** Probably too gentle to give S7 the "new act" separation on its own. If you like the direction, the next step is a stronger version: 1.25–1.3× and a longer hold. It works best combined with X5's stillness just before it. |
| **X3** | S7 release: charge lost into ink, not grey (`s7rel=INK`) | 19.47–21.70 | `cut7.dim_cf`: regions cut away by the blade dim toward ink instead of toward paper. | From the second cut on, the cut-away regions go dark. The kerf edges and the red blade read as bright lines. At the release, the mark sits lit inside a dark frame, and the paper arrives at about 21.1 as a change of light. | **The biggest single improvement in stills** (mean pixel difference up to 122/255). It fixes the grey-mud climax. Risk: S7 becomes darker overall, so the switch to paper is now a large luminance jump. I read that as the point, but judge it in motion. |
| **X4** | CHASE: off-axis approach (`chase=ARC`) | 8.00–9.80 | `paper.cam_chase`: a sin² arc of up to 360 units left, a lower lens and a 4° lean, zero at both ends. Motion-blur samples go from 9 to 16 in this window (no strobed line). | The SPEED plate and FIG. 10 are seen at an angle from about 8.6 to 9.2 and square up for the portal. The red line sweeps across the floor instead of running straight up the frame. | **Noticeable but the least important.** It reduces the "slide" look; it doesn't transform it. It is the most expensive per frame. |

## Render cost (measured, 4 processes, full resolution)

| Experiment | Frames | Wall time | Per frame (wall) | Compared with baseline |
|---|---|---|---|---|
| X1 | 111 | 16.1 min | 8.7 s | same |
| X5 | 63 | 6.4 min | 6.1 s | same |
| X2 | 36 | 2.4 min | 4.0 s | same |
| X3 | 67 | about 11 min (the run was interrupted, so this is estimated) | about 10 s | same |
| X4 | 54 | 17.7 min | 19.6 s | about 1.8× (16 motion-blur samples instead of 9) |

**Adopting all five does not need a full-film render.** Frames outside the affected windows are bit-identical, so only these frames need re-rendering:

- 240–293 (X4);
- 415–650 (X1, X5, X2 and X3 together, since they touch neighbouring time).

That is about 290 frames, roughly **50–60 min** at full resolution. The masters would then be spliced and the film re-encoded with the untouched 2C mix: about 5 min.

## Technical risks

- **Container restarts** killed the background renders twice during this round. The fix is in `scripts/resume_missing.sh`: it re-renders only the missing frames and checks every PNG first.
- **Combining X1 and X5.** They are designed to join at 17.40, where the X1 profile ends at path speed 1. They have only been rendered separately. The combination must be checked as one render before production.
- **X2 + X5 + X3 together** change the whole 17.4–21.7 stretch. Judge them as a sequence, not one by one.
- **Disk:** 7.2 GB free. Experiment PNGs use 673 MB and are not committed (`**/frames/` is git-ignored).

## What I'd keep (subject to your eye)

1. **X3:** strongest.
2. **X1:** answers the 14–17.4 brief directly.
3. **X5:** the stillness before S7.
4. **X2:** only in a stronger version.
5. **X4:** optional.

Nothing has been adopted. The approved baseline stays the reference until you decide.
