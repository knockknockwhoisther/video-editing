# Iteration 2C: precision, choreography and finishing

**The product:** `renders/ONE_LINE_2C_1080x1920.mp4`, one continuous 25.00 s film at 1080×1920, 30 fps, with the 2C mix.

**Supporting material:**

- `renders/COMPARE_original_2B_2C.mp4`: the whole film side by side, original | 2B | 2C;
- `renders/it2b_full.mp4`: the full 2B film, rendered from the frozen 2B code (`film7_it2b/`) for this comparison;
- the sequence experiments C1–C3 and contact sheets (below);
- `evaluation.md`: the critical evaluation and quality assessment;
- `sound/`: the sound plan and checks.

**Preservation:**

- All previous work is untouched: `final/`, `film/`, `stage5/`, iterations 01, 02 and 02B.
- 2C's code is `film7/` (new modules `cut7.py`, `outro7.py`, `sound7.py`; changes in `crest7.py`, `typeworld.py`, `paper.py`, `page7.py`, `mark.py`, `forge7.py`, `v7.py`), snapshotted in `scripts/`.
- Every 2C choice is a switch in `v7.py`, so every alternative below can still be rendered: `S7V="cutT=E"`, `S7V="relief=FRAME"`, `S7V="outro=A"`, `S7V="fold=2B"`.

---

## 1. S7 CUT: six decisive cuts (`film7/cut7.py`, `shard=CUT6`)

**What changed from 2B:**

- 2B cut 14 times (9 slant, 5 level) at a uniform 0.076 s interval, which read as slashing.
- 2C cuts six times. Each cut is a different construction line of the mark, and each has one visual job. The mark is sculpted from the outside in:

| # | Cut | Line | What it does |
|---|---|---|---|
| 1 | ARRIVAL | slant c = 1036 (D's notch) | The S6 line settles from c = 1046 onto the notch line and presses into the image: the line becomes a blade. |
| 2 | CEILING | level y = 630 | Everything above the mark slips and loses its charge (dims toward paper). |
| 3 | FLOOR | level y = 1090 | Everything below. |
| 4 | LEFT | slant c = 554 | A's outer wall. |
| 5 | RIGHT | slant c = 1105 | D's outer wall. |
| 6 | SPINE | slant c = 901 | The release: the strike runs round all four outlines, everything that is not the mark falls away, and the four pieces separate. |

**Physical, deliberate cutting:**

- Between cuts the blade **lifts off the image**: 170 units toward the lens, with its shadow on the image showing the gap. It then turns and slides to the next line, hovers, and **drops** (expo-in) onto contact.
- On contact a hot flash runs the length of the cut, a paper kerf opens (2–4 px), and the outer piece slips 9 units away along the cut's normal.
- The blade is never moving during a dwell. Those are the short stillnesses between events. The spine is never lifted.

**Timing explored in motion (C1):**

| Variant | Cut times (delta) | Result |
|---|---|---|
| E | even half beats | Metronomic. The release comes late (2.44), so the pieces barely separate before the ink. |
| **P (selected)** | pairs: ARRIVAL + CEILING, FLOOR + LEFT, RIGHT, then a **0.46 s held breath**, then SPINE | Rhythm with intent. The held breath before the release is the one real pause in S7, and it leaves time for the separation. |
| A | accelerating, early release (2.14) | The longest aftermath, but the accelerating cuts start to read as a flurry again. |

**Debris and depth separation:**

- The off-cuts fall like heavy paper, not confetti:
  - spin 10–26°/s (2B: 50–150);
  - they recede in depth (vz 1800–2600) under gentle gravity;
  - they fade out within 0.55 s.
- They are staggered by distance from the mark's centre, so the frame empties from the inside out.

**Four distinct pieces:**

- After the release the pieces lift off in the order B, D, C, A (the two that touch the spine first). Each is a print with 60 units of thickness, at its own depth: A 1500, B 2900, C 1750, D 3500.
- Each turns to **its own moment of the race** (its own footage clip), crossfading 0.22–0.50 s after the release.
- Ink then fills each piece **from the spine side**, one every 0.12 s.

**The lock transition:**

- In 2B the full-frame line popped to a 1600-unit segment at d = 3.56 (mark.py's handoff).
- In 2C the spine **contracts** over 3.30–3.56 onto exactly the segment mark.py starts from: half-length 800, centred under the wordmark's base line.
- The line then rotates level, lifts the wordmark, and drops into the hairline (section 4).

## 2. TIME RELIEF: the line and the staircase (`crest7.relief`, `typeworld._geometry`)

**What changed from 2B:**

- In 2B the line climbed the window, then left the staircase in a free arc over its top (catmull curve) and fell to the floor. The line, the slats and the camera had no geometric relationship.
- 2C rebuilds the line from the steps' own geometry: it is recomputed every frame from the slats' current depth.

**Alternatives built and compared in motion (C3):**

- **STAIR (selected):**
  - The line goes over the top step and **walks down the staircase**: seven risers and six treads, a right-angle turn at every depth transition (corners filleted at r = 26 so the ribbon stays crisp).
  - At the bottom it **lands in the gap between the T and the H**, which lie flat on the floor at that moment (x = 864; T ends at 810, H starts at 916). It turns 90° onto the underline's line and runs on.
  - The tread depth (176) was chosen so the last riser lands in that gap.
  - The slats now settle firmly (spring 2.4 Hz, ζ 0.8) before the line walks them, and stay until 13.32 (world time) so the walk is seen. The red staircase then outlives the slats in the black, as a drawn diagram of the moment.
- **FRAME:**
  - On the steps, the line is divided across the time layers: each slat carries its piece displaced. The pieces **reconnect** into one straight line at the instant the camera's glide passes the alignment point (anamorphic, solved from the camera at world time 12.86).
  - Then it frames the staircase: roofline, one plumb drop.
  - The divided layers are a good idea at 12.8–12.9, but the alignment lasts only a few frames. The roof-and-plumb reads as a spike during the whip.
- **ARC (2B):** kept selectable for reference.

## 3. THE FOLD (`page7.one_items`, `paper._est_keys`, `fold=2C`)

**What changed from 2B:**

- **The cropped ONE is gone.** ONE leaves the way it arrived: after the drop it sinks back into its slot letter by letter (E, N, O, 4.98–5.48 s), the exact reverse of its spring entrance.
  - In 2B it lay on the page under the craning camera and filled the bottom of the hang frame, cropped.
  - The hang now opens on a clear page: TRAJECTORY, the figure cards, and LINE. with its red full stop.
- **The camera trucks laterally while the page rises:**
  - The camera moves about 1,100 units sideways over 5.25 → 6.40 (key offsets +1150 → +520 → +40). Its aim follows only about half of that (+520 → +260 → +90), so the near elements cross the frame while the far wall barely moves: LINE. and its red full stop slide across, the figure cards drift, and the wall stands still behind them.
  - This is real parallax, and it lets LINE. leave the frame sideways.
  - The camera rolls slightly into the move (−2°) and eases out into the dive on 6.72, so the chase starts from the line.
  - My first truck (+360 → +150, aim following 85 %) rendered correctly but was **not visible** next to 2B in the contact sheet. Under the quality gate it was rebuilt at three times the size and re-rendered before delivery.
- **Framing of the photographic elements:** the truck lands so that at 6.4–6.7 the figure cards sit centre-right with TRAJECTORY to the left. In 2B they drifted toward the right edge as the camera craned up.
- The fold timing itself (spring from 5.49, 0.5 Hz) was kept. In motion it is slow and heavy, as a large sheet should be, and the wall standing (6.47) now has a sound.

## 4. The final three seconds: ONE STROKE slate (`film7/outro7.py`, `outro=R`)

**Interpretation of "one stroke outro slate":** the slate is drawn by the surviving red line, in one continuous stroke, the way the 2B DRAW prototype ("ONE STROKE") made the line a pen.

**Shared by both versions:**

- The line lifts the wordmark, drops, and widens into the hairline.
- The last gesture is the line leaving the frame to the right at the hairline's height. The line continues.

| Version | What the stroke does | Verdict |
|---|---|---|
| **R restrained (selected)** | The hairline is the only stroke. ONE LINE. settles under it (tracking eases in), A SPECULATIVE FILM types. A long held stillness with a 3 % push, then the head accelerates out of frame. No plate furniture. | The mark gets the frame to itself. The stillness reads as intended, not empty, because the line is still to complete its movement. |
| A animated | From the hairline's right end the pen keeps going: down, along the foot, up, across the top, back to the junction. It draws a plate with a caption panel in one stroke, stamping registration targets as it passes; FIG. 11 types; 6 % push; then it exits. | Technically complete, but the red box frames the logo like a template, crowds the ™, and adds red that competes with the wordmark. More is happening, and the ending is worse for it. |

The 2B crop marks, registration targets and FIG. 11 are removed in R.

## 5. Sound

See `sound/sound_design_plan.md` (timing map, layers, implementation requirements) and `sound/sound_checks.md` (objective checks).

- **I cannot listen.** The mix is built, re-timed to the 2C picture (including the inverse of the TIME RELIEF time warp) and measured. It is not heard, and not claimed finished.

## 6. Pacing

See `evaluation.md`, section "Pacing audit", measured on the rendered films (`motion2c.py`).
