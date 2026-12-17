# Iteration 2: evaluation

Everything below was judged on rendered motion. I watched frame strips at 4–9 frame steps and full frames at the critical moments, against the original final film and Iteration 1. **Sound was not heard:** I cannot listen. The mix is unchanged from v1, and nothing here was judged by ear.

## What to watch

| File | What it is |
|---|---|
| `renders/SELECTED_4.9-13.6.mp4` | **The selection working together**, 8.7 s continuous: the fold, the portal, the line-lit corridor and the crest into the type world. Rendered from one code path (`S7V=sky=D,corr=B2,crest=B2,shard=C`). |
| `renders/G1_sky_grid.mp4` | S2/S3, 5.9–8.4 s: Original, Iteration 1, A (monuments and sun), C (printed monuments), **D (the fold)** |
| `renders/G2_corridor_grid.mp4` | S4, 9.9–12.6 s: Original, Iteration 1, A (panel light), B (the line is the light), **B2 (restrained)**, C (A+B) |
| `renders/G3_crest_grid.mp4` | S4→S5, 12.3–13.6 s: Original, Iteration 1, A (louvres), B (staircase), **B2 (time relief)**, C (louvres and echoes) |
| `renders/G4_shards_grid.mp4` | S7, 19.3–22.3 s: Original (= Iteration 1), A (cards), B (panes), **C (shadow first)** |
| `renders/G5_opening_grid.mp4` | 0–1.2 s: Original, Iteration 1, the It2 fix ("ON_") |
| `comparison_frames/G*_frames.jpg` | Still rows from each grid at 4–5 moments |
| `renders/*.mp4` | Every treatment on its own, at 540×960 preview resolution |

Grids are at 360×640 per column. The treatments are previews at half resolution, with the final film's mix laid under them.

## The passage as a whole (`renders/SELECTED_4.9-13.6.mp4`)

- The three selections hold together across both seams:
  - paper to portal: the SPEED plate frames the portal before the dive;
  - corridor to type world: the light hands over neutral, then the time relief dissolves onto the plan.
- A new concern visible only in the continuous render: **SPEED is on screen for about 4 s (5.3–9.3 s)**. It is now the dominant image of the first half of the film. It may want to arrive later or leave earlier, which a camera move could do.

## Selection, and why

### S2/S3 sky: **D, THE FOLD** (round 2). A, B and C were rejected.
- **The image:** the far end of the page hinges up into the sky on a spring (4.95–6.3 s), carrying the drafting grid and a printed plate, "PL. 02 TRAJECTORY / ELEVATION" with **SPEED** set on it.
- **Shadows:** the sun is behind the camera, so the cards' shadows run ahead toward the fold.
- **Why it is the strongest:**
  - It adds no foreign object.
  - It reuses the film's two core gestures, the hinge and type on paper, at world scale.
  - It finally composes the upper half of the 9:16 frame.
  - It frames the portal like a poster at 8.4–9.0 s (`comparison_frames/G1_sky_frames.jpg`, last row).
- **Why A failed:** it was the most technically elaborate treatment (extruded type, projected shadows, a separately blurred far pass). It looked like generic 3D lettering, and the vertical frame cropped the words to "SON", "ON S" and "SPON". This is the clearest case in the iteration of complexity that is not sophistication.
- **Why C and B failed:** C's halftone faces read as pale outlines. B's halftone horizon read as dirt in the sky (stills only; not rendered in motion).
- **Remaining issues in D:**
  - The rising fold happens mostly above the frame while the camera is still pitched down. You see a world that has already folded rather than the fold itself. A camera move that watches the page stand up would be the real moment; see Iteration 3.
  - The shadows of cards behind the camera enter as large grey wedges at the frame edges. They read as light, but they are a little heavy.

### S4 corridor: **B2, the line is the light (restrained)**.
- The corridor has no light of its own. The line emits:
  - the walls are revealed by their distance to the stretch of line nearest them;
  - the glass floor glows and reflects along the line;
  - the line carries a hot core and a red-only bloom.
- B2 differs from B only in the size of the head pool. In B it read as a magenta spotlight disc; in B2 it is a tight hot spot. **The difference between B and B2 is small;** the grid shows it honestly.
- A (panel light) is the more neutral, "correct" lighting, but it says nothing.
- **Concerns:**
  - The red floor glow tints large areas of the frame. That stretches the "one racing red" rule from *the line* to *the light the line casts*. I think that is defensible, but it is your call.
  - Far walls are now darker than in v1, so some footage reads less.

### S4→S5 crest: **B2, TIME RELIEF** (round 2).
- The exit window splits into seven slats, each showing the rider later than the one above it. The slats step back in depth into a staircase of moments, labelled "−0.07 S … −0.45 S".
- The camera passes over it, the steps dissolve into the black, and the move lands on the THROTTLE plan.
- **This is the biggest change from v1:** the only transition that was just a tilt is now designed.
- **Problems:**
  - It lasts about 0.45 s at the camera's fastest pitch. Some viewers will read it as a flourish rather than a statement.
  - The staircase is crisp at 12.75–12.95 s and smeared at 13.0 s.
  - The line appears twice in the crest frames: it climbs the window, then continues on the plan. That reads as two parallel strokes for about 4 frames.
- **The rejected crest treatments:**
  - A (louvres) became a venetian-blind smear.
  - B's slats were too thin and left footage debris on the plan.
  - C (louvres plus echoes) is nearly indistinguishable from A at the sampled moments; the echoes add only mud.
  - At 13.15 s B2 is the only version that lands cleanly on the plan. Original, Iteration 1, A and C leave a band of footage at the bottom of the frame, and B leaves debris (`comparison_frames/G3_crest_frames.jpg`, row 4).

### S7 shards: **C, SHADOW FIRST**. This area is not solved.
- **The idea:** the shards are placed anamorphically (they form the mark only from the lock viewpoint). C puts the projector *at* that viewpoint, so the cards' shadow on the far wall is always the finished mark. The mark should exist as a shadow before its geometry catches up.
- **In the render it barely reads:**
  - the orbit is too shallow to separate the shadow from the cards;
  - the many red copy lines dominate the frame.
- **What C does fix:** A and B leave stray grey squares under the finished mark (a defect). C's shadow hides behind the mark and fades.
- **Verdict:** none of A, B or C makes a substantial visual difference in S7. It needs a rethink, not decoration.

### Iteration 1 defects
- **"ON_" at 0.3 s: fixed.** The E rises as a soft motion-blurred shape rather than a hard bar (`comparison_frames/G5_opening_frames.jpg`).
- **Stray echo rule at about 8.1–8.4 s: fixed.** The dark dashed rules that began abruptly near the camera are gone in every It2 render (`G1_sky_frames.jpg`, row 3: Iteration 1 column against the It2 columns).

## The red line as a material
- **On paper:** a lacquer sheen (a lighter core inside the stroke). It is visible at full resolution and subtle at 360 px.
- **On black:** an emissive core with bloom and, in the corridor, light cast on the world.
- This is the first time the line *does* something to its surroundings rather than sitting on them.

## Quality gates

| Gate | Target | Status after Iteration 2 |
|---|---|---|
| Art direction | Exceptional | Closer. S2/S3 is now a place with an idea (the fold). The corridor has a lighting concept. S7 is still the v1 art. |
| Composition | Exceptional | The upper frame in S2/S3 is composed. The SPEED plate over the portal is the best new frame. |
| Motion | Exceptional | The fold and slat springs are good. The crest is very short. The S7 orbit is unchanged. |
| Typography | Highly refined | The SPEED elevation plate and the time labels extend the system. The crest labels are small at 1080 px. |
| Compositing | Highly refined | Far pass, projected shadows, emission, bloom and glass. Seams are matched (the corridor light hands over to S5 neutral). |
| Transitions | Distinctive | The crest: yes, briefly. The drop (S1→S2): improved by the fold, but the fold happens off-frame. |
| Camera | Cinematic | **Not met.** I lowered the chase camera; otherwise no new choreography. You asked for more ambitious camera choreography, and this iteration did not deliver it. |
| Micro-detail | Finished | Two It1 defects fixed. New: the double line in the crest, and the heavy shadow wedges in S2/S3. |
| Sound | Integrated | Unchanged. Not heard. |
| Coherence | Consistent | Yes. Every selected treatment reuses the film's grammar: the hinge, paper, figures, time labels and the line. |

## Scores

These are for the film as it would be with the selections above, against your 6.5 for v1 and my ~7.0 for Iteration 1. **Your assessment outranks mine.**

| Dimension | v1 | It1 | It2 | Reason |
|---|---|---|---|---|
| Creative identity | 7.5 | 7.5 | 7.8 | The fold and the time relief deepen the idea rather than decorate it. |
| Art direction | 6.5 | 7.0 | 7.5 | S2/S3 and S4 now have concepts. S7 does not. |
| Composition | 6.0 | 6.8 | 7.3 | The upper frame is composed in S2/S3. |
| Typography | 7.0 | 7.6 | 7.8 | The SPEED plate. The crest labels are too small. |
| Motion graphics | 6.0 | 6.9 | 7.1 | The fold and slats spring. The crest is rushed. S7 is untouched. |
| Compositing | 5.5 | 6.7 | 7.3 | Light that comes from somewhere. Matched seams. |
| Transitions | 6.5 | 6.5 | 7.1 | The crest is designed. The drop is improved but the fold is off-frame. |
| Camera | 6.5 | 6.7 | 6.8 | Not addressed beyond the camera height. |
| Sound | 5.5 | 5.5 | 5.5 | Unchanged; not heard. |
| **Overall execution** | **6.5** | **~7.0** | **~7.3** | A real visual difference in three of the four areas. Still well short of 8.5. |

## What still separates this from 8.5

1. **Camera choreography.** The film's camera is still the v1 path: a chase, a dive, a crane over the crest, an orbit.
   - The fold wants a camera that *watches the page stand up* (a low tracking shot at 5.0–6.0 s).
   - The crest wants a beat of hang time over the staircase.
   - S7 wants an orbit wide enough to reveal the shadow mark.
2. **S7 needs a new idea.** For example, the red copy lines *cut* the paper into the shards; the geometry comes from the line instead of being placed next to it.
3. **Sound.** Not heard and not changed.
4. **Finishing:** the crest's double line, the S2/S3 shadow wedges, label sizes, and grain per world.

## Recommendation

Approve the direction of **sky D, corridor B2 and crest B2** (or tell me where you disagree). Treat **S7 as open**.

Before Iteration 3 I would want your view on one decision: whether the red light the line casts in the corridor stays within the palette rule.
