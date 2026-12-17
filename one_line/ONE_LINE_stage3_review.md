# ONE LINE — Stage 3: Experiments, Evaluation, Recommendation

## Deliverables

| File | What |
|---|---|
| `experiments/A_continuous_line.mp4` | 6.0 s, editorial world: the page and the tilt into space |
| `experiments/B_spatial_dive.mp4` | 6.1 s, spatial world: the visor portal and the black corridor |
| `experiments/C_type_architecture.mp4` | 5.5 s, typographic world: THROTTLE as architecture and the counter of the O |
| `experiments/D_logo_transformation.mp4` | 5.8 s, brand world: the line becomes the mark and locks on the music cut |
| `ONE_LINE_contact_sheet.jpg` | seven frames per experiment, grabbed from the rendered mp4s |
| `ONE_LINE_creative_direction.md` | Stage 1 direction document |
| `exp_a.py` … `exp_d.py`, `_lib/ol.py`, `_lib/wl.py`, `run.py` | the scripts that render everything (`python3 run.py a b c d --scale 1.0`) |
| `graphics/` | tracking data, the clean plate, build stills (`*_stills.jpg`) and each experiment's mixed audio (`.wav`) |

### Specs (all four)

- Video: 1080×1920, 30 fps, H.264 High (CRF 17).
- Audio: AAC.
- Loudness: −13.9 to −14.3 LUFS, true peak −1.8 to −1.9 dBTP (measured from the mp4s with ebur128).

### Song windows

Each experiment plays its own window of Gangsta Gangsta, so the sync carries straight into the 25 s cut.

| Experiment | Song time |
|---|---|
| A | 6.86–12.86 (drop at 4.88 s) |
| B | 12.97–19.07 |
| C | 19.07–24.56 |
| D | 25.18–30.98 (music cut at 3.66 s = song 28.84) |

### How it was made

- **Renderer.** A purpose-built 2.5D/3D renderer (Skia, Python):
  - real perspective cameras;
  - footage, type and vector paths on planes in 3D, with manual near-plane clipping;
  - extruded type with footage on the faces;
  - the red line as a 3D ribbon of constant world width;
  - fog;
  - true sub-frame motion blur, 4–12 samples per frame.
- **No stock elements.** There are no stock elements, no generative video and no upscaling.
  - The only image sources are the supplied footage and the supplied logo (vector-traced from the JPG).

---

## A: THE CONTINUOUS LINE

**What is rendered**

- **The page.**
  - A paper page on a 12-column grid. ONE opens from wide tracking.
  - The photograph (FIG. 1) is graded warm-mono, with only the kerb reds kept.
- **The racing line.**
  - At 0.6 s a red dot appears on the rear-tyre contact patch, and the bike draws the line.
  - The line is the tyre's real path: tracked frame by frame, 11:05.30 → 11:08.90, played at 1.18×.
  - It is painted *under* the bike, using a clean-plate matte.
  - Every beat drops a tick with the source timecode of that frame.
- **The turn.** The line turns a measured 90° and threads the counter of ONE's O. The camera follows it up the page to LINE.
- **The drop (4.88 s).**
  - The camera tilts from top-down to a three-quarter view, then to a low chase.
  - LINE and five figures hinge up off the page on sixteenths. Each one clicks.
  - The line becomes a perspective line running to the horizon.

**Strengths**

- It is the most "designed" frame of the four (0–4.6 s).
- The line is genuinely *the bike's* line, not a graphic laid on top.
- The beat ticks with source timecodes make the music, the footage and the typography one system.

**Weaknesses**

- After the drop the world is thinner than the page was: there is lots of blank paper, and the standing figures are small.
- LINE's hinge reads as a smear for about 3 frames.
- The chase's last second is the least composed moment in A.

---

## B: THE SPATIAL DIVE

**What is rendered**

1. **The chase.**
   - A low chase along the line on the paper floor (over TRAJECTORY set on the floor).
   - The camera banks into the S of the line. Standing photographs give parallax.
2. **The approach.**
   - One photograph stands across the page: the head-on rider, 12:00.9.
   - The footage ramps down to 15 % speed. The label counts it: "FIG. 5 … % SPEED".
   - The camera aligns on his tracked visor, which is measured with crop marks.
   - The line lifts off the floor and flies into it.
3. **The portal.**
   - The visor becomes a hole in the photograph: a real composite of two worlds, with the black world visible *through* it.
   - It opens (iris), the music drops out for 0.30 s, and the camera passes through on a sub impact.
4. **The corridor.**
   - A black corridor whose walls are footage: twelve moments, each labelled SRC.
   - The line runs on the floor with a red bloom. The camera banks through an S-bend, with doppler whooshes panned to each passing panel.
5. **The exit.**
   - The corridor ends in a portrait window. The camera cranes up to it.
   - The line climbs the window and splits it into two moments of the same rider (SRC 01:52.6 | 01:56.0).

**Strengths**

- The portal is the signature transition of the project.
  - It is a real spatial event (a hole in a photograph, a second world behind it), not a zoom-and-dissolve.
  - The 0.3 s silence before it lands.
- "Footage as environment" is literal: the walls are the film's other shots.

**Weaknesses**

- TRAJECTORY on the floor is too foreshortened to read; it works as texture only.
- Near the visor and on the 1180-unit walls, the 640×268 source is visibly soft. This is the accepted limitation.
- For 2–3 frames, the iris edge shows faint stepping from the motion-blur samples as it accelerates. Stage 5 should use more samples (or an analytic blur) for those frames.
- The exit window ends at about 95 % of frame, not perfectly full-bleed.
- B → C has no seam yet. B ends on footage; C begins on a black floor seen from the sky.

---

## C: TYPOGRAPHY AS ARCHITECTURE

**What is rendered**

1. **From the sky.**
   - THROTTLE lies flat on a black floor, seen from above as a vertical spine of paper type.
   - The red line underlines it (a fast pen stroke, audible).
2. **The letters stand.**
   - On sixteenths the letters hinge up into 1050-unit monoliths: extruded 320 deep, with footage on every face, ink sides and paper hairline edges.
   - Each latch has a tuned metallic click, rising in pitch.
3. **The swoop.**
   - The camera swoops from the sky to the floor: a crane-down plus a change in viewing direction.
   - It tracks low along the letters at speed.
4. **Through the O.**
   - The camera banks hard left and follows the line as it loops out, lifts and threads the counter of the O.
   - The counter is a tunnel the depth of the letter.
   - Behind it the next racing shot waits. It opens to fill the frame as the camera brakes.

**Strengths**

- This is the most original piece, and the closest to "type as architecture" in the literal sense.
- Copy is used sparingly: one word, read three ways (spine, monoliths, tunnel).
- The camera language has the most contrast here:
  - from the sky to the floor;
  - from a 90° view change to tracking;
  - from a bank to a tunnel;
  - from braking to stillness.

**Weaknesses**

- During the hinge (1.4–1.9 s) the letters are partly blurred fragments.
- At the tracking stage the footage-on-faces is dark and busy.
- The final shot is a narrow portrait slice of a 16:9 source (about 150 of 640 px wide), so it is soft.
- *Fixed in this pass:* concentric ghost outlines of the O's hairline edge as the camera entered the counter. The edge is now dropped on the O at that moment, and the sample count raised to 12.

---

## D: THE LOGO TRANSFORMATION

**What is rendered**

1. **The pivot and the sweep.**
   - The racing shot from C's ending, split by the vertical red line.
   - The line pivots to **62.2°**, the slant of the mark's shards (measured from the supplied logo and annotated).
   - It splits into two sweepers that wipe the footage off the page outwards. They leave eight parallel copies: a flat page of slanted lines.
2. **The reveal of depth.**
   - The camera moves, and the lines were never flat. Each pair hangs at a different depth (1500–3500), on the plane of one shard.
   - The camera swings through them. Each shard flashes with footage on a half-beat, and a far grid wall gives away the depth.
3. **The alignment.**
   - The camera returns to the single viewpoint from which everything lines up (anamorphic alignment).
   - The shards fill with ink on sixteenths.
4. **The lock.**
   - The eight lines converge into one. It turns level under the wordmark.
   - On the music cut (3.66 s) it lifts the red wordmark into place: silence, a sub, a long ping.
   - The line drops and widens into a hairline. ONE LINE. tracks in.

**Strengths**

- The ending is earned.
  - The audience has watched the mark's own geometry (its slant, its four shards, its red) being built by the line.
  - It snaps together exactly when the music stops.
- The palette resolves naturally: black shards, red wordmark, paper. These are the logo's own colours and the film's palette.

**Weaknesses**

- The mark is vector-traced from the supplied 736 px JPG, so its curves are very slightly polygonal at this size. If an official vector file exists, it should replace the trace in Stage 5.
- The wordmark lift (0.12 s) is fast. It may need 2–3 more frames to read.
- The end frame is spare in the lower third.

---

## Evaluation (1–10)

| Criterion | A | B | C | D |
|---|---|---|---|---|
| Visual sophistication | 8 | 8 | 9 | 8 |
| Camera movement | 6 | 9 | 9 | 7 |
| Transition quality | 6 | 9 | 8 | 9 |
| Typography | 9 | 5 | 10 | 8 |
| Compositing | 8 | 8 | 7 | 8 |
| Visual identity (palette, line, system) | 9 | 8 | 8 | 10 |
| Sound design | 7 | 9 | 7 | 9 |
| Originality | 7 | 8 | 9 | 8 |
| **Total / 80** | **60** | **64** | **67** | **67** |

The scores are my own, and they are critical.

- A loses points after the drop.
- B loses points on type.
- C loses points on compositing softness in the hinge and in the portrait slice.
- D loses points on camera, which is deliberately restrained until the swing.

## Improvements made during Stage 3

Every change below was made after viewing rendered stills or frames.

- **A**
  - The line now passes **under** the bike: a clean-plate matte.
  - Post-drop head speed is continuous (no jump).
  - Panels have correct aspect (cover crop).
  - Panel shadows are lighter.
  - A cascade of five standing figures on sixteenths replaces three late ones.
  - 9-sample motion blur during the tilt removes strobing.
  - LINE's hinge is eased.
- **B**
  - The camera passes the visor offset from the line, which removed a frame-filling red band.
  - The iris now opens at a constant zoom ratio, with 12 samples and a softened edge.
  - The vertical climb of the line is drawn with the window's normal, so it is now visible.
  - The time-split uses clearly different moments.
- **C**
  - The opening was re-framed: the word reads as a vertical spine instead of being cropped at both ends.
  - The final shot is now head-on (it was a crop of legs).
  - The camera passes the counter above the line, which removed a frame-filling red band.
  - The O's hairline is removed inside the tunnel, which removed ghost rings.
- **Overwritten files.** The first full renders of B and C were overwritten by these fixes. All earlier stills sheets and every earlier project file are untouched.

## Recommendation

**Build the film from all four, in order A → B → C → D.** They are designed as consecutive song windows and as one continuous line. The question is not which one to choose but how to join them.

**Priorities for Stage 4**

1. **A after the drop.** Make it denser and closer:
   - figures stand nearer the line and larger;
   - the chase is shorter.
   - A should hand over to B's banking chase sooner (the plan gives A 4.9 s plus about 1 s of tilt).
2. **The B → C seam, the one missing join.** The best candidate:
   - B's exit window falls backwards and becomes the floor (the hinge in reverse);
   - the camera keeps rising into C's sky view, where THROTTLE is lying on that floor.
   - This uses the page-hinge device from A in reverse: the system rhymes.
3. **C's hinge.** Slow the first two letters so the move from type to architecture reads before the cascade.
4. **D's lift.** Lengthen it to about 0.2 s, then hold the end card to 25.0 s. The music is already silent after the cut.

If the film must lose time, it should compress A's post-drop section and B's paper chase. It should keep the portal, the counter and the lock.

**Not done (as instructed):** no full 25-second film, no EDL, no final file. Waiting for approval.
