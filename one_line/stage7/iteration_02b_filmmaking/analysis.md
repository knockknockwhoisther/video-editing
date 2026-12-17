# Stage 7 · Iteration 2B — Filmmaking

**Brief:** Iteration 2's direction (THE FOLD, the line-as-light corridor, TIME RELIEF) is approved conceptually, but not as finished. The biggest gap was filmmaking. This cycle covers:

- camera choreography first;
- the fold's composition and pacing;
- a full rethink of S7, with the red line as the force that creates the shards;
- finishing items;
- a film-wide motion review.

The original film, Iteration 1 and Iteration 2 are untouched. Iteration 2's scripts are snapshotted in `iteration_02_visual_complexity/scripts/`, and this iteration's in `scripts/`. No full film was rendered.

**Sound disclosure:** I cannot hear audio. The mix is the Stage 5 mix, unchanged. Two consequences:

- **TIME RELIEF:** the speed ramp re-times the picture only, so the mix is not slowed under it.
- **S7 CUT:** the new cut events (on 1/8 beats) have no dedicated sound design yet. The old S7 sounds (sweeps, flashes) now play under different images.

Both need a listening pass and a re-cut of the S7 effects before any final render.

---

## 1. Camera choreography (highest priority)

### 1.1 THE FOLD (reel 4.88 – 9.77): the paper transforming, witnessed

**Iteration 2.** The camera cut its way from the top-down page into the chase, and the page folded up far away in the haze. You were told about the fold rather than shown it.

**2B choreography.** One continuous move with seven keys (`paper._est_keys`, Pchip on position, target, focal length and roll). The page carries its own figure cards and the line.

| Reel time | Move |
|---|---|
| 4.84 → 5.25 | **Crane up and back from the page.** The camera leaves the top-down page view on the drop and rises while it tilts toward the horizon. The editorial page becomes ground: the first perspective shift. |
| 5.25 → 5.80 | **Decelerating hang.** Focal length 1050 → 840 widens the world. The camera settles behind the "ONE LINE." page, looking down the line toward the horizon. |
| 5.49 → 6.6 | **The far end of the page stands up.** A spring at 0.50 Hz with damping 0.74: a large, heavy sheet that does not snap. The crease is inked, the side edges are stroked, and the standing face takes a shade off the ground (−5.5 %). A grid runs on it, and a soft gradient shadow is cast toward us. During the rise the haze lifts and the far layer is held in focus, because the page is the subject of the shot. |
| 5.80 → 6.72 | **Crane forward and up with a tilt-up** (new in 2B round 2). The foreground type ("LINE.", then the cards) slides out the bottom of frame while the rising wall takes over the top. The composition hands over from type to architecture *while* the wall stands. |
| 6.72 → 7.30 | **The dive, on the beat.** An accelerating push down onto the line, with 10-sample motion blur, landing in the chase that runs toward the now-vertical sheet. |
| 7.3 → 9.77 | **Chase to the portal.** A re-shaped z-curve (`_CZ2`) gives a long deceleration toward the plate. The plate frames the portal at 8.8–9.3. |

What this achieves:

- the viewer sees the paper become a vertical environment;
- the line runs on the horizontal page and then toward a page that is now a wall;
- the move has acceleration (dive), deceleration (hang, approach) and perspective shifts (top-down → horizon → upward).

### 1.2 TIME RELIEF (reel 12.30 – 13.70): a relationship with the staircase

**Iteration 2.** The camera passed the staircase at constant speed. The temporal separation of the slats (each slat holds the same shot at a different moment) flicked past in about 8 frames.

**2B choreography (`cine7.py`):**

- **Speed ramp (picture time).** Reel and path time separate between 12.30 and 13.70. The rate falls smoothly to 0.28× at reel 13.00 (path ≈ 12.85), where the staircase is fully deployed. A cosine catch-up then reaches a peak of 2.06× and lands on the plan at 13.35–13.4, rejoining the reel exactly at 13.70. Measured: reel 12.9 → 13.1 covers only 0.06 s of path. The shutter scales with the rate, so the slow section is crisp and the catch-up smears.
- **Lateral glide.** The camera tracks 520 units sideways across the staircase (a cosine bump centred on 12.86), so the slats parallax against each other: depth you can read.
- **The line rides the steps.** It climbs each slat as one continuous stroke at the slat's own time. The old second "climb line" behind the slats is gone, which fixes the double red line.
- The top slat stays in the window plane (the `push` exponent changed), so the staircase reads as rising from the window rather than floating.

**Result:** for about 0.4 s the viewer stands beside a staircase of moments; then the film snaps back to speed.

### 1.3 Transitions are physical camera moves

- **Page → world** (4.84) is a crane.
- **World → fold → chase** (6.72) is a dive.
- **Chase → portal** (9.77) is the approach through the plate's window.
- **Corridor → crest** goes through the glide and ramp above.
- **S6 → S7** (18.93): the arriving line pivots to the mark's slant and *becomes the first cut*. There is no dissolve, and it is the same line.

---

## 2. THE FOLD: composition and pacing of the SPEED plate

**Iteration 2.** A giant SPEED word stood on the risen sheet and dominated about 2 s of screen.

**2B.** The plate is now a **ruled architectural drawing** mounted on the sheet (`sky7.plate_items`):

- a frame trimmed on between 6.95 and 7.55, with registration ticks;
- mono labels: "PL. 02", "TRAJECTORY / PLAN", "SCALE 1:2.2";
- the plan of the line itself drawn as a polyline (the real `line_x(z)` from 0 to the head), with station ticks every 2000 units ("2+000" …);
- SPEED kept, at cap 1150 and α 0.88, as the plate's title in the top-left corner.

Timing:

- **Arrival:** SPEED appears 7.25–7.6, after the dive, as the camera settles.
- **Duration:** it is readable from about 7.6 to 8.8.
- **Departure:** it leaves as the camera approaches. The plate frame then becomes the portal's surround at 8.8–9.3.

It is an element of the environment that you pass through, not a title card.

---

## 3. S7: the line as the force that makes the mark

The Iteration 2 shadow treatment was not polished further. I prototyped three substantially different concepts and rendered each in motion (`renders/s7proto_*.mp4`, reel 18.9–22.3, grid `G3_S7`). All three hand back the same state at delta 3.56: four black shards assembled from the lock viewpoint, plus one red line on the slant along c = 901. So S8 (wordmark lift, plate, ONE LINE.) is unchanged. The code is in `film7/forge7.py`, selected with `S7V=shard=CUT|DRAW|RAISE`.

### A · DRAW: "One stroke" (construction)

**What it does:**

- The line is a pen moving in 3D. It draws D's outline at depth 3500, swoops forward to draw A at 1500, dives back to B at 2900, and comes forward to C at 1750. It then exits up c = 901.
- Each outline floods with ink the instant it closes, with closures on half beats.
- The camera rides beside the pen. The whole trail hangs in space as one unbroken red line until the camera reaches the lock view, where the drawing collapses into the flat mark.

**Verdict:**

- The mid-orbit frames (one red line threading four black shapes in depth) are genuinely beautiful.
- But the concept reads as a pen-plotter logo trace, the most familiar logo-animation trope. The first 0.8 s (only D's outline, slowly) is thin.
- It does not use the race at all: the footage simply fades away.

### B · RAISE: "The lift" (construction, anamorphic)

**What it does:**

- The race image is printed on a paper wall. The line wipes it off, winds back and sweeps across.
- Behind the sweep, the four shards rise out of the wall toward the lens as black blocks. The blocks are extruded along the lines of sight, so from the lock viewpoint their sides vanish and they collapse into the flat mark.
- The line rebounds and settles on c = 901.

**Verdict:**

- The rising monoliths and the anamorphic collapse are the most "architectural" of the three, consistent with the typographic world.
- But the line's causal role is weak: the blocks rise when it passes, a relationship of timing, not of force.
- About 0.5 s of empty paper remains between the wipe and the sweep.
- The grazing view turns the shards into long grey bars that read as unrelated geometry for most of the orbit.

### C · CUT: "The blade" (cutting / separating), **selected**

**What it does:**

1. The line arriving from S6 is already a cut. It settles onto D's notch line (c ≈ 1036) and the incision opens.
2. **The cuts.** The line slashes the race image along the mark's own construction lines:
   - seven slant cuts on 1/8 beats (0.92–1.40), each a hot head travelling the length of the cut and leaving an incision that cools into a paper-white kerf;
   - five level cuts (1.62–1.92).
3. **The reveal.** Just before the last cut, the off-cuts lose their charge (washed toward paper), and the mark appears *lit inside the race image*. That is the key frame: delta ≈ 2.1, reel ≈ 20.45.
4. **The release.** On the half beat (delta 2.137) the line makes its last cut, c = 901, which is never healed and stays as the one line. The off-cuts fall away under gravity, in a wave from the mark outward.
5. **The prints.** The four pieces pull apart in depth as prints with thickness, footage still running on their faces, while the camera leans round them. They ink over on the beats (2.95 + i·¼ beat) and converge into the mark at the lock view.

**Why it was selected:**

- It is the only concept where the line is unambiguously a physical force: it cuts, and the geometry exists *because* of the cuts.
- The mark is cut out of the race itself, which is a narrative statement rather than decoration: the brand is literally made of the racing.
- The one line that survives into S8 is the last cut.
- It inherits the hero image from S6, so S6 → S7 is continuous.

**Refinements after the first prototype** (`s7proto_CUT` = first pass, `s7_CUT` = refined):

| # | Change | Why |
|---|---|---|
| 1 | Cooled incisions became paper kerfs instead of dark lines | They read as cuts, not drawings |
| 2 | The "reveal" beat, with the off-cuts dimmed through a colour filter on the image itself | It cannot separate from the image in depth sorting, which an overlay did |
| 3 | The fall made calmer: spin 50–150°/s instead of 160–340°/s, drift away from the lens, faster fade, stagger from the mark outward | The first pass was an explosion of large blurred slabs crossing the lens |
| 4 | The orbit starts after the debris has cleared (peak at delta 2.78) | So the separation of the four prints in depth is what the camera shows |
| 5 | The cut set reduced to the mark's real lines | D's notch line c ≈ 1036 is shared by both halves of D, and is where the S6 line lands |

**Known weaknesses of CUT (not yet solved):**

- The 12 cuts in about 1 s are a flurry. It is energetic, but individual cuts are not legible; it reads as a rhythm.
- Thin off-cut slivers between nearby lines (886/901, 1008/1036) fall as debris.
- It has no sound design yet.

---

## 4. Finishing

| Item | 2B |
|---|---|
| Double red line in the crest | Fixed. One stroke rides the slats; the background climb line and its core are suppressed while the staircase is up (`crest7.line_on_steps`). |
| Heavy shadow wedges | Shadows are now a linear gradient from base to tip (α → 0), with 2.4× blur. Soft, directional, no hard black wedges. |
| SPEED plate hierarchy | Plate first, word second (section 2). |
| Corridor red | The glow is concentrated in a narrow 150-unit band behind the head, fading over 1800 units, fading out entirely before the crest. Light pools are weighted by distance along the line (exp(−Δs/1600)). The red is now where the line is, and only there. |
| Motion curves | Section 5. |

---

## 5. Film-wide motion and transition review

`motion_review.py` samples the whole reel every 0.25 s without rendering the film. It renders frame pairs (t, t + 1/30) of the current code at quarter scale and measures image motion with dense optical flow, as median and 90th percentile in px/frame at 1080 wide. It does the same on the final v1 film. The chart is `comparison_frames/motion_curves.png`; the data is `motion_curves.csv`.

Findings are in `motion_findings.md`.
