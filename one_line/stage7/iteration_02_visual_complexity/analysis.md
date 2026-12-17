# Iteration 2, visual complexity: analysis and treatments

**Brief:** raise the creative ambition. Every area gets several *visual treatments*, each a combination of techniques serving one idea. They are rendered and compared against the original and Iteration 1, and only then is one selected. The red line should become a material. Fix the Iteration 1 defects.

**The principle used to judge every treatment:** an effect is kept only if it carries an idea that belongs to this film (the line, the page, the hinge, time made visible, typography as architecture). An effect that is merely added is cut, however much it costs to build.

All treatments come from one codebase. `film7/v7.py` selects them with `S7V="crest=A,sky=A,corr=B,shard=A,line=1"`, so each comparison is like-for-like. The engine (`_lib/ol.py`), the Stage 5 code (`film/`) and the final film are untouched.

---

## 1. The crest (S4→S5, 12.3–13.6 s)

**Problem**
- In v1 and Iteration 1 the camera simply tilts over the exit window.
- It is the only transition in the film that is just a camera move, and the most smeared moment.

**Idea**
- The window comes apart **in time** as we go over it.
- It is cut into ten horizontal slats. Each slat shows the rider a little earlier than the one above it, a slit-scan: the image shears, so time becomes visible.
- Each slat is labelled with its offset (−0.08 S … −0.68 S), so the typography explains the image.
- The break-up starts at 12.42 s, while the window fills the frame, and carries across the seam: it is computed in world coordinates in the corridor and in local coordinates in the type world, so it is continuous at 12.821.

**Treatments**

| | Treatment | Combination |
|---|---|---|
| A | **Louvres** | Slats hinge open top-first on individual springs (the film's hinge grammar) and turn their faces up to the rising camera. They catch a top light: the shading is computed from each slat's normal. A paper edge lights up as each tilts. The type world's floor plan shows through the gaps, and the line threads the slats. |
| B | **Time staircase** | The slats step back in depth, each later moment further away: a staircase of moments that the camera descends over into the type world. From behind, the slats show paper backs. |
| C | **Louvres + echoes** | A, with each slat trailing two decaying echoes of its earlier angles (frame echoes). |
| — | Iteration 1 | Reference. |

**Also:** the crest gets adaptive motion-blur density (14 samples, 0.35 shutter), against the 8 samples and 0.5 shutter that smeared it in v1.

## 2. S2/S3, the paper world as a place (5.9–8.4 s)

**Problem**
- Iteration 1 added cards, mounts, callouts and echo rules, but the world still had no horizon, no light and an empty upper 40%.

**Idea**
- The paper world is lit by **one low sun**, and it has a **skyline of type**.

**Treatments**

| | Treatment | Combination |
|---|---|---|
| A | **Type monuments + raking sun** | SPEED and PRECISION stand on the horizon as ink monoliths, about 5,200 units tall, flanking the portal photograph like gate-posts. A low sun ahead and to the right projects *every* standing thing onto the floor as an exact geometric shadow (an affine projection of its outline): the cards, the portal photograph and the letters. The shadows rake diagonally across the drafted floor, and the red line runs through bands of light and shade. The far layer is its own pass, with its own aerial perspective and a slight depth blur, composited between the floor and the standing world. The chase camera is lowered from 280 to 205 units, so the world towers. |
| B | **Halftone horizon** | A single giant halftone print of a racing frame (ink dots on paper, playing slowly) closes the world as a backdrop wall. |
| C | **Printed monuments** | The monuments' faces carry halftone footage (typography × footage × print), under the original light. |
| — | Iteration 1 | Reference. |

**Assessment from stills**
- **B was rejected** (`stills/sky_B.jpg`). At horizon scale the dots stop being an image and read as dirt in the sky.
- **C** (`stills/sky_C.jpg`) reads as pale outlined paper letters. It is delicate but weak at chase speed.
- **A** went through three rounds of stills before rendering:
  - `stills/sky_A.jpg`: shadows fell out of view and the words crowded the centre.
  - `stills/sky_A2.jpg`: a raking side sun and the words moved apart.
  - `stills/sky_A3.jpg`: taller words, a lower camera and less haze.

## 3. The black world's atmosphere (S4 corridor, 9.9–12.6 s)

**Problem**
- Iteration 1 gave the floor glass reflections.
- The corridor was still a uniformly lit gallery of footage on black. The light came from nowhere.

**Idea**
- Decide where the light comes from, and let that decision carry meaning.

**Treatments**

| | Treatment | Combination |
|---|---|---|
| A | **Panels are lights** | Every footage wall throws a pool of its own average colour onto the glass (additive), with a faint luminous band at the horizon. |
| B | **The line is the light** | The corridor is unlit. The red line is its only light source: it emits along everything it has drawn, and older stretches are cooler. The walls are revealed, and very slightly warmed, by their distance to the nearest emitting stretch, so the head *reveals* the corridor as it passes. The floor glows along the line, a pool travels with the head, the glass reflects it, and the line carries a hot core and a red-only bloom. Near the seam the light hands over to S5's neutral exposure, so there is no jump. |
| C | **A + B** | Panel pools at reduced strength under the line light. |
| — | Iteration 1 | Glass only. |

## 4. S7, the shards in a lit space (19.3–22.3 s)

**Problem**
- In v1 and Iteration 1 the shards are thin outlines in depth.
- The orbit reads only through the position of the shards.

**Idea**
- A projector light sits just above-left of the lens. Each shard throws its *exact* silhouette onto the far grid wall, offset by its depth: nearer shards throw further.
- Depth is therefore legible even when the camera is still, and the finished mark keeps its shadow on the end card.

**Treatments**

| | Treatment | Combination |
|---|---|---|
| A | **Cards** | The shards are paper cards with thickness. They pop to depth on springs, show shaded sides in the orbit, and flatten into print as the mark converges. They also carry the projector shadows, and footage still flashes on the half beats. |
| B | **Panes** | The shards hold dimmed footage through the whole orbit, flaring on the beats, with projector shadows. The orbit weaves deeper between them (yaw −55°, distance 1,150). |
| — | Original / Iteration 1 | Unchanged in Iteration 1. |

## 5. The red line as a material

The line now changes material with the world it passes through, and it is not a flat ribbon anywhere:

- **On paper:** a lacquer sheen. A lighter core (24% of the width, 60% opacity) along the drawn line, so it reads as glossy printed ink on matte fibre.
- **On black:**
  - an emissive hot core (red pushed toward white, 30% of the width);
  - a red-only bloom (a screen composite of a two-radius blur of the line's red);
  - in the corridor (treatment B), the line is the light of the world: wall reveal, floor glow, a pool, and reflection in the glass.

## 6. Iteration 1 defects

- **"ON_" at 0.3 s.** Each letter's opacity now follows its own rise, so a sliver at the slot is faint rather than an underscore. The first 0.9 s now has motion blur, with five samples and a 0.4 shutter.
- **Stray echo rule (8.3 s).**
  - **Cause:** the rule was clipped where it ran close under the camera, so it began abruptly mid-frame.
  - **Fix:** the echo rules now exist only from 350 units ahead of the camera, built in short chunks whose opacity fades in over the next 2,000 units. They materialise in the distance instead of starting at a cut.

---

## 7. Round 2: what the first renders taught, and what changed

I watched the first renders frame by frame against the original and against Iteration 1. Three of the four selections changed because of what they showed.

### Sky: A was rejected in motion, and D ("THE FOLD") was added
**Why A failed** (`renders/sky_A.mp4`):
- In motion the monuments read as generic extruded 3D lettering, which is exactly "technical complexity, not sophistication".
- The 9:16 frame crops them to "SION" and "SPE", so they never read as words.
- They pre-empt S5, where typography becomes architecture.
- The upper half of the frame was still empty.

**The idea behind D**
- The paper world is one sheet. As we drop onto it (4.95 s), the far end of the page **hinges up on a spring**, the film's hinge grammar at world scale, and becomes the sky.
- It carries the drafting grid up into the upper frame and a printed elevation plate, "PL. 02 TRAJECTORY / ELEVATION", with **SPEED** set on it.
- The sun moves behind the camera, so the cards' shadows run *ahead* of us toward the fold, converging with the grid.
- No new objects are added: the existing world folds.

**Three sizing rounds** (`stills/sky_D.jpg`, `sky_D2.jpg`, `sky_D3.jpg`):
1. The word was unreadable (the sheet was drawn over it).
2. The word was huge and cropped to "PEE" in motion (`renders/sky_D.mp4`), a copy accident that would be read the wrong way.
3. The crease was moved to 24,000 units and SPEED sized so it stays whole in the 9:16 frame from 5.9 s to 9.0 s (`renders/sky_D3.mp4`).

### Crest: B2 ("TIME RELIEF")
**What the first renders showed:**
- A (louvres) opens into a venetian-blind smear at the fastest part of the camera move.
- C (echoes) is muddier still.
- B (staircase) was the most legible, but its ten thin steps lasted about 0.3 s, and the top slats were left behind as a smeared footage blob under the THROTTLE plan at 13.1–13.3 s.

**What B2 changes:**
- Seven deeper slats (340 units per step), so the staircase reads as architecture.
- Larger offset labels.
- The steps dissolve into the black between 12.92 and 13.12 s, so the crest lands cleanly on the plan.

### Corridor: B2 ("the line is the light", restrained)
- B was the right idea.
- But its moving pool under the head read as a magenta disc: a spotlight cliché.
- B2 shrinks it to a tight hot spot (radius 260, 26%). The light now lives in the emissive floor glow, the wall reveal and the glass reflections.
