# SUPERBIKE REEL — Four Creative Directions

Stage: **concept development**. Four directions, each tested with three rendered experiments that use the
real footage and the supplied music. No full film has been rendered. P1–P6 / "#6: FROM THE GRID" were set
aside on purpose. None of these directions continues the shard montage.

All experiments are 540×960 (half of the final 1080×1920), 30 fps, H.264 + AAC, −14 LUFS (±0.3), true peak
≤ −1.8 dBTP as encoded. Every effect described under "Experiments" exists in the rendered files. Anything
marked *(proposed)* is part of the 25 s plan and has **not** been rendered yet.

```
concepts/
  concept_comparison.jpg       contact sheet: 4 directions × 3 experiments × 3 moments (grabbed from the mp4s)
  creative_directions.md       this file
  _lib/cx.py                   shared toolkit (skia vector type, tracking, stabilisation, 3D panels, audio)
  concept_01/  THE LINE        C01_E1_continuation · C01_E2_measure · C01_E3_line_to_logo
  concept_02/  AFTERIMAGE      C02_E1_chronograph · C02_E2_time_displacement · C02_E3_afterimage_logo
  concept_03/  PRINT RUN       C03_E1_paste_up · C03_E2_photocopier · C03_E3_riso_logo
  concept_04/  ONE TAKE        C04_E1_droste_dive · C04_E2_corridor_gate · C04_E3_anamorphic_logo
```
Each folder has a README, `build.py` (re-renders everything, `--stills` for a check sheet) and `graphics/`
(caches, stills sheets, soundtracks).

---

## 01 — THE LINE

**A. Identity.** Racing reduced to one geometric act: the line. One measured line runs through the
whole film. The footage is evidence and the graphics are the measurement. The line ends as the 62.2° slant
of the logo's shards, so the brand mark is revealed as the line itself. Tone: cool, exact, confident.

**B. Graphic design system.** Warm paper #EEECE6, ink #141414, one red #E1063C used for the line and
nothing else. Inter (variable 300–900) for large headlines set *on* the line. IBM Plex Mono for
measurements (source timecode, angle in degrees, lean). Strict grid: everything hangs from one page line at
−18°. Photos are rotated plates with hard edges, and the type knocks out between paper and ink.

**C. Footage manipulation.** Hough line detection finds the kerbs, track edges, white lines and rails in each
shot. Each shot is then rotated and stabilised (ORB + RANSAC with the subject masked out) so its line lies
exactly on the page line. CSRT tracking of helmet and tyre measures the real lean angle live.

**D. Motion language.** Slow, deliberate pans along the line, then snap re-crops on the beat. Text rises out
of the line like a blade. Pen-stroke drawing (path progress) for the logo. No shakes, no flashes.

**E. Sound design.** The music stays mostly clean. A thin "pen" tick on each measured number, dry engine
samples cut on the line matches, and a hard music cut at the logo.

**F. 25 s structure.**
- 0–3 s: a red line is drawn across blank paper. The first photo snaps onto it ("ONE").
- 3–11 s: 6–8 graphic-match cuts. The line never moves while the world changes around it. Labels count timecode.
- 11.7 s (drop): "LINE." Re-crops double in speed. The lean measurement on #6 *(E2 shows this)*.
- 16–21 s: the line accelerates. Photos become thin slivers along it. Angle readouts climb.
- 21–23 s: the line rotates to 62.2°, the shards are traced and filled, and the wordmark wipes in on the music stop *(E3)*.
- 23–25 s: logo + "SLANT 62.2°" footnote. Silence and room tone.

**Experiments (rendered).**
- **E1 Continuation:** five match cuts along one line. ONE / LINE set on the line.
- **E2 Measure:** live tracked lean axis, protractor and readout.
- **E3 Line to logo:** photo squashes into the line, line rotates, shards traced, wordmark.

---

## 02 — AFTERIMAGE

**A. Identity.** Speed is not shown by cutting faster. It is shown as damage to time and to the eye: one
bike several times in one frame, one image running at several moments, light burned into the screen. The
logo is the afterimage left on your retina. Tone: hypnotic, nocturnal, a little dangerous.

**B. Graphic design system.** Near-black #0A0908, amber #FF9A3C, warm white #FFE9CF. Instrument Serif
Italic for the few spoken lines ("all at / once."). Small, widely tracked Inter caps for captions
("N EXPOSURES · ONE FRAME"). Type gets the same treatment as footage: amber echo trails, i.e. type with time
smear. A tungsten grade with lifted, warm blacks.

**C. Footage manipulation (the core of the idea).**
- Clean-plate chronophotography: a median background plate, the bike cut out by difference, and stamped every 0.4 s.
- Strip time displacement: vertical strips of one shot run up to 1 s apart.
- Slit-scan rows.
- Long-exposure accumulation (mean + max).
- A retinal afterimage in complementary colours.

**D. Motion language.** Very little camera motion. The movement comes from time. Things accumulate, smear
and lag, then snap together on the beat. Transitions are "time fronts" (a diagonal seam where one moment
replaces another).

**E. Sound design.** Echo and pre-delay on the music for the stamps. A sub drop and then a 3.5 kHz tinnitus
ring at the burn-out. The music is cut at the white-out and returns softly under the afterimage.

**F. 25 s structure.**
- 0–4 s: darkness, then one amber exposure, then two, then four *(E1)*.
- 4–11.7 s: strip displacement on head-on shots. Each beat pulls the lagging strips forward *(E2)*.
- 11.7 s (drop): the time-front wipes the film into slit-scan fly-bys. "all at / once."
- 15–21 s: a fast rhythm of chronographs. Each stamp hits on an 8th note. The podium appears as an exposure stack.
- 21–23 s: the long exposure burns to white on the music stop *(E3)*.
- 23–25 s: the logo appears as an afterimage, then develops into its real colours. Ring fades.

**Experiments (rendered).**
- **E1 Chronograph:** N exposures of one pass in one frame.
- **E2 Time displacement:** 8 lagging strips, then a time-front seam into a slit-scan.
- **E3 Afterimage logo:** long exposure burns white, then the complementary afterimage develops into the logo.

---

## 03 — PRINT RUN

**A. Identity.** The race as a hand-made fanzine. Nothing is projected: everything is printed, torn,
taped, photocopied and stamped. The glossy sport is translated into an analogue, imperfect, punk object
that fits the hip-hop track. Tone: loud, physical, cheeky.

**B. Graphic design system.** Newsprint #EEE6D2 with riso inks: fluorescent pink #FF48B0, blue #0078BF,
yellow #FFE800 and toner black. Ransom-note headlines (mixed fonts on paper scraps), typewriter captions,
rubber stamps. Torn deckle edges, masking tape, drop shadows.

**C. Footage manipulation.**
- Two-ink dithered riso separations with misregistration.
- Adaptive-threshold xerox that loses a generation per beat ("COPY 03").
- Footage is only ever seen as prints.

**D. Motion language.** Stop motion at 12 fps over the 30 fps grid, with positional jitter. Prints slap in on
beats with a small overshoot. The scan bar is the transition. Nothing glides.

**E. Sound design.** The most integrated of the four: synthesised paper slaps, tape rips, copier sweeps and
stamp thumps, all quantised to the beat, so the sound design becomes percussion on top of the track.

**F. 25 s structure.**
- 0–3 s: a blank sheet. A stamp: "PRINT RUN 01". A copier light sweeps.
- 3–11.7 s: a paste-up builds on the beat. Prints, tape, ransom "FLAT / OUT" *(E1)*.
- 11.7 s (drop): the scan bar runs and the page becomes a xerox that degrades every beat *(E2)*.
- 15–21 s: fast flipbook. Riso passes flip ink on each beat. The rider is cut out and taped onto the track.
- 21–23 s: a clean sheet slaps down. The logo is printed in passes and snaps into register *(E3)*.
- 23–25 s: "#6" stamp, "print run — 1 of 1".

**Experiments (rendered).**
- **E1 Paste-up:** prints on the beat, tape, ransom headline.
- **E2 Photocopier:** riso sheet, scan bar into a degrading xerox, back to riso.
- **E3 Riso logo:** prints, a clean sheet, pink and black passes into register, stamp.

---

## 04 — ONE TAKE

**A. Identity.** Twenty-five seconds, zero cuts. The commercial is a single unbroken forward camera move.
Every shot is hidden inside the one before it, and the camera never stops. The edit is the message:
relentless momentum. One-line pitch: *"No cuts."* Tone: kinetic, immersive, technological.

**B. Graphic design system.** Void black #050505, acid chartreuse #D7FF3A only for keylines, gates and
flashes, and white. Unbounded (wide, weight 800) for the words you fly through (FASTER, NO CUTS.). Small
tracked Unbounded labels as a flight instrument (DEPTH 3.18, Z 021.5 M, 04 / SRC 489.6).

**C. Footage manipulation.**
- Droste nesting: each shot is cropped so the next shot sits inside the rider's helmet, and the camera dives in at a constant exponential rate.
- Footage as architecture: panels on corridor walls, perspective-warped with near-plane clipping and depth fog.
- Logo pieces at true depths (anamorphic).

**D. Motion language.** Only forward. Speed surges on every beat. The camera steers through the counter of
a letter. Radial speed blur toward the vanishing point. The only "transitions" are spatial: through a visor,
through a gate.

**E. Sound design.** Doppler whooshes panned per panel (alternating L/R), a sub hit at each portal, a
riser into the gate, and the music low-passed before the drop and opening on it (the camera "breaks out").
Hard music stop on the anamorphic lock.

**F. 25 s structure.**
- 0–3 s: black, then a single helmet. The dive starts slowly (one level per 2 beats) *(E1)*.
- 3–11.7 s: eight nested levels, each a different shot, through visor after visor. Labels count depth.
- 11.7 s (drop): one level per beat. "NO CUTS." slams across the last level.
- 13–20 s: the camera exits into the corridor of panels, surges on beats and steers into "FASTER" *(E2)*.
- 20–22 s: through the A into the fastest shots, keylined in acid.
- 22–23.2 s: logo fragments stream past at different depths. The camera arrives on the music stop and they lock *(E3)*.
- 23.2–25 s: logo + "ONE TAKE — 0 CUTS". Silence and ring.

**Experiments (rendered).**
- **E1 Droste dive:** 8 nested levels into helmets, "NO CUTS."
- **E2 Corridor gate:** 3D panel corridor and a flight through the counter of the A in FASTER.
- **E3 Anamorphic logo:** depth-scattered pieces that align only from the final camera pose.

---

## How they differ

| | 01 THE LINE | 02 AFTERIMAGE | 03 PRINT RUN | 04 ONE TAKE |
|---|---|---|---|---|
| What speed *is* | geometry (a line, an angle) | time (lag, accumulation) | noise / energy (print, beat) | momentum (never stopping) |
| Footage role | evidence, measured | raw material for time | printed matter | architecture you fly through |
| Space | flat page, 2D | flat frame, layered in time | flat paper, layered sheets | true 3D, perspective |
| Cut grammar | graphic match cuts | time fronts / no cuts | slaps, scan bars | no cuts at all |
| Colour | paper, ink, 1 red | black, amber, warm white | newsprint + riso inks | void, acid, white |
| Type | Inter + Plex Mono, on the line | Instrument Serif italic + tracked caps | ransom, typewriter, stamp | Unbounded 800 as architecture |
| Rhythm | calm then precise | hypnotic, accumulating | jittery stop motion | continuous acceleration |
| Logo | traced from the line | burned-in afterimage | printed in passes | assembles from one viewpoint |

---

## Critical evaluation

These judgements are made from the rendered experiments, not from the written intentions.

| Question | Pick | Why (and the runner-up) |
|---|---|---|
| 1. Most visually distinctive | **03 PRINT RUN** | In a feed of glossy motorsport edits, newsprint and fluorescent pink is the frame you stop on. Runner-up 02: chronophotography is rarer, but darker and quieter on a phone. |
| 2. Strongest art direction | **01 THE LINE** | Every element follows a rule: one line, one angle, one red, two typefaces. Nothing is decorative. 03 is louder but more borrowed. |
| 3. Most effective typography | **01 THE LINE** | Type is set *on* the measured line and rises out of it. The numbers are real measurements, so typography carries information. 04's "FASTER" gate is the best single type moment, but there is no wider type system yet. |
| 4. Most creative footage manipulation | **02 AFTERIMAGE** | It makes the footage do things it never did: N exposures in one frame from a clean plate, strips at different moments, a long exposure. 04 is close (footage as 3D space). |
| 5. Most sophisticated motion graphics | **04 ONE TAKE** | True 3D projection, a constant-rate droste, a flight through a letter counter and depth-correct anamorphic assembly. Highest technical ceiling. |
| 6. Most interesting transitions | **04 ONE TAKE** | There are none in the usual sense: you pass through a visor into the next shot, and through the A into the next world. 01's geometric match cuts come second. |
| 7. Strongest visual identity | **01 THE LINE** | A single frame is recognisable without the logo (paper, one red line), and the device belongs to the brand: the line *is* the logo's slant. 03's identity is strong but generic to riso culture. |
| 8. Most memorable opening | **04 ONE TAKE** | Diving into a helmet visor to find another race inside is an immediate hook in the first second. |
| 9. Strongest ending | **02 AFTERIMAGE** | The screen burns white and the logo appears where your own eye puts it. It is the only ending that involves the viewer's body. 04's anamorphic lock is the cleanest and most satisfying runner-up. |
| 10. Most memorable commercial | **04 ONE TAKE** | It explains itself in two words ("No cuts"), it is built for vertical, it pulls you forward for 25 seconds, and it has a story shape (dive, corridor, break-out, lock). |

### Weaknesses (honest)

**01 THE LINE**
- Cerebral. Against a hard hip-hop track it can feel too polite. Energy relies on re-crops, not on the image.
- Only about 6–8 shots have a measurable line. The others would need a weaker justification, or would leave the system.
- Paper and white space make the small 640×268 footage look smaller.
- Risk of reading as a design-portfolio piece rather than a sports film.

**02 AFTERIMAGE**
- The dark amber world fights daylight footage. Grading green circuits to tungsten has a limit, and the reel loses its colour.
- Chronophotography needs a static camera. Only one shot (666) has one, so a full film would repeat that trick or fake it.
- The afterimage is subtle on a bright phone in daylight. Strip displacement can read as a glitch effect if overused.
- The serif-italic poetic tone is the furthest from the music.

**03 PRINT RUN**
- The riso/zine look is a recognisable trend (streetwear, music posters). Distinctive in motorsport, but not ownable.
- Stop motion at 12 fps works *against* speed. The bikes look slower than they are.
- Busy. Over 25 s, constant paper slaps risk becoming a texture rather than a story.
- The handmade world sits awkwardly next to a slick corporate logo. The cheekiness could look like a parody.

**04 ONE TAKE**
- The weakest graphic identity: black, acid and wide type is the generic "tech / esports" look. The concept is strong and the styling is not yet.
- Droste and panels magnify the 640×268 source heavily. The inner levels of the dive are visibly soft (E1 shows this), and the corridor hides it better than the dive.
- Constant forward motion for 25 s can become monotonous. It needs deliberate changes of speed and space (the experiments show only one change, at the gate).
- "No cuts" is a stylised claim (the dive hides the cuts). That is fine for an ad, but the illusion must be clean.

### Recommendation

**Develop 04 ONE TAKE, art-directed with the system of 01 THE LINE.**

- It is not the easiest. 03 is the easiest to extend: a print filter over a beat edit.
- It is not the closest to the previous work. FROM THE GRID was a cut-heavy shard montage. ONE TAKE has no cuts and no shard montage, and the logo only appears at the end.
- It has the strongest idea, the best opening and the highest ceiling as a commercial.

Its one serious weakness is generic styling, and that is exactly 01's strength.

**Optional fifth direction (hybrid), proposed and not rendered: "ONE LINE".** The clear creative reason:
the one continuous camera move *needs* something to follow, and THE LINE provides it.
- The camera travels along the single red racing line, through the droste levels, down the corridor and through the gate.
- The line stays the only colour. The acid chartreuse is dropped and replaced with the red line, plus paper-white keylines on black.
- The flight instrument becomes 01's Plex Mono measurements (angle, depth, timecode).
- At the end, the line the camera has followed rotates to 62.2° and becomes the shards of the logo, while the anamorphic pieces lock around it.

This fixes 04's identity problem and 01's energy problem in one move. It is a proposal only. If you prefer it,
the next stage (6–8 prototype sequences covering the full 25 s, with a contact sheet and EDL) would be built
on it. Otherwise, any of the four can go forward as it stands, or modified.

---

**Waiting for your selection or changes before any full-film work.**
