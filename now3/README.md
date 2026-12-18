# NOW IS A SURFACE: V3, "Inside every image is another time"

61.7 s · 1920×1080 · 23.976 fps · song from 1:30.58 to a hard stop at 2:30.6
Final: `renders/now_is_a_surface_V3.mp4`. First full render, kept for the record: `renders/now_is_a_surface_V3_r1.mp4`.

## Stage 1: what was wrong with V2
Each V2 sequence was built in its own frame of reference: a ribbon, cards, carved type, an anamorphic assembly. The viewer recognised each technique on sight, so the film read as five demonstrations.

- **Kept:** the time volumes, depth, mattes, optical flow, the motion-compensated time sampler, and the grade.
- **Abandoned:** cards, particles, point-splat 3D objects, extruded or carved type, and the black void.

## Stage 2: three prototypes on real footage (`scripts/`)
| prototype | question | result | verdict |
|---|---|---|---|
| P1 `tele.py` + `reg.py` | Can the camera's movement organise time? Frame-to-frame homographies on the far region put another moment inside the picture at the point the camera travels toward. | Seamless on still scenery; only motion and scale betray it. Uncanny. The causeway turned out to be a rising pull-back, so its *past* is at its centre. | the grammar |
| P2 `chrono.py` | Can a subject's representation depend on its history? Registered past instances are left standing where they were. | Clean and photographic, but it reads as familiar sports chronophotography. | rejected |
| P3 `advect.py` | Can one subject's motion reorganise another world? The causeway is advected by the skier's optical flow. | Beautiful paint, but the footage loses its identity: a known liquify/datamosh look. | rejected |

## Stage 3: the system
**Inside every image is another time.** The film is a stack of six worlds:

causeway ⊃ skier ⊃ chase ⊃ stadium ⊃ spiral ⊃ causeway

Each world lives inside the previous one at the point its camera travels toward. That point is tracked through the footage's own optical flow (`tunnel.track`). Nearer objects in the parent occlude it, using monocular depth. Every world keeps playing while it is visible.

- **One continuous flight:** no cuts from the first frame to the hard stop at 60 s.
- **Sound drives the construction.** Travel P is integrated from the song's low-end energy, phrase by phrase (`film3.travel_table`): the bass moves us through the film, surging on kicks and gliding in quiet bars. In the bass break (587–695) travel stops and every world freezes while the song keeps playing.
- **Transitions are consequences.** Most worlds are found where the camera is heading. The chase-to-stadium transition is subject-anchored instead (`tunnel.align`): the chase view rotates and scales until the F1 car's pose matches the stadium car's, while the environment reorganises around the car outward. The car stays a car; its world changes.
- **Shapes rhyme across worlds:** the oval stadium bowl contains the spiral stairwell, and the spiral's well contains the opening shot.
- **Typography written in time** (`film3.letters`): ZINDAGI stands on the opening skyline. Inside the letters the city is about 1.4 s ahead (registered) and printed warmer. Nearer objects stand in front of the word.
- **Climax.** At the bottom of the spiral we arrive back in the film's opening shot. Then the camera pulls back out through every world at an even pace, about 1.5 s per world, in silence from 1283. It arrives on the 146.31 s downbeat at the opening frame, which now visibly holds every other world inside it, all playing at once. The film's first image contained the film.

## Sound (`scripts/sound3.py`)
- **Acoustic depth:** the deeper the travel, the further away the song (less top, more room, slightly quieter). It returns close and dry on the downbeat.
- **Air:** the sound of air comes from the travel speed itself.
- **Bass break:** the picture freezes while the song doesn't.
- **Silent pull-back:** only the air, then 200 ms of nothing, then the downbeat.
- **End:** a hard stop, then the title in silence.

**I cannot hear audio.** The sound was checked by levels per section, peaks and NaN checks only.

## Review (stage 6) and rework (stage 7)
Review used a contact sheet every 12 frames, full-resolution stills of difficult frames, and frame-difference measurements over all 1480 frames. **I did not watch it in motion.**

r1 defects:
- a hard snap at 587, where the nested world hadn't filled the screen before the hand-off
- a spiky occlusion mask at about 890, from noisy stadium depth
- a hidden pop when the car-to-car transition went from nested to active
- **the weakest section: the climax pull-back.** It crossed five worlds in about 4 s with pops of 23–69 at the switches.

Reworked:
- nests now fill the screen before every hand-off
- smoother depth for the occlusion masks
- the car-to-car transition's nested and active states now match
- the pull-back starts 60 frames earlier and runs at an even pace

## Honest evaluation
- **Strongest images:**
  - the skier's world found on the causeway horizon, her spray continuing the road
  - the spiral stairwell with the opening shot at the bottom of its well
  - the stadium bowl holding the spiral, which holds the causeway
  - the car staying a car while the world around it becomes a stadium
  - the final frame containing the film
- **Familiar territory:** the nested oval windows are this film's signature, but nested windows and infinite zooms do exist as a genre. What I believe is new here is that the nests are live, real-time, flow-tracked, depth-occluded footage, that travel is driven by the music's low end, and that the structure closes into a loop. Whether that is enough to escape the "infinite zoom" association, I can't judge without seeing it in motion.
- **Softness:** nested worlds are magnified up to 2.5× before hand-off, so they're soft at that moment. The skier footage is heavily motion-blurred in the source.
- **The letters** in the opening read partly as a title over the skyline. The temporal difference inside them is subtle.
- **Missing shots:** the donut, dust, orbit and chicane shots aren't used. Their camera motion doesn't give a stable point of travel (the donut registration had only 4–13 inlier matches).
- **No motorcycle:** the source contains none.

Build data (`build/`) is regenerable and kept out of git. V3 reuses V2's depth, mattes and flows from `now2/build/`.
