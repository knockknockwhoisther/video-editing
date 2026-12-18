# NOW IS A SURFACE

57.6 s · 1920×1080 · 23.976 fps · song "Zindagi Meri Dance Dance" 1:30.58 → 2:26.6
Final: `renders/now_is_a_surface_v3.mp4` (H.264 Main@4.0, AAC, loudnorm −14 LUFS)

## The idea
The brief said *the image has a memory*. The film goes further: **the image is a cut through its own memory.**
Every shot is stored as a solid block of time V[t, y, x]. A frame is just the surface t = s(x, y) intersected
with that block. A normal frame is a flat surface. Change the shape of the surface and you get every effect in this film,
and the cuts too, because a cut is where the surface crosses from one block into the next. Nothing is laid over the image:
every pixel is a real sample of a real source frame, taken at a time that the surface decides.

## Structure (with the song)
| frames | act | what the surface does |
|---|---|---|
| 0–217 | **Anomaly → rule** | the causeway shows a step along a rotating line (one side of the frame is 30–60 frames behind), then a tilt (slit-scan). A diagonal seam is the cut into the rider. |
| 217–434 | **Echo** | the rider's frame turns into rings of time flowing outward; the dust shot erupts through a circular hole in time; a ribbon tilt sweeps into the chase |
| 434–678 | **Breaking it: outside time** | the camera leaves the flat image. The chase becomes a solid block; its sides are the frame's edges over time, and the car's whole route glows inside as a cold trace. The camera orbits it and returns to the flat frame exactly. |
| 678–896 | **Media** | four analogue machines, each one a time-surface: tape (time error per scanline, tears on kicks), CRT (rolling beam with persistence), film (18 fps intermittent motion, gate weave, frame-line roll), halftone print (CMYK screens, misregistration, dot gain flood). Each machine's own failure opens into the next shot. |
| 896–1222 | **Climax: the word** | ZINDAGI is cut into the chase as windows into other moments, then rises in 3D. Each letter is a tower of time, its walls the footage along the letter's edge. The letters sink, then open into the causeway. |
| 1222–1380 | **Resolution** | the causeway again. The camera pulls back to the whole reel shown as 10 blocks side by side and sweeps through all of them. The film's first frame returns (with the song's first half-second), then a hard stop, then the title. |

## Signature moments (several systems at once)
1. **The chase as an object** (470–678): a 3D block renderer textured with time slices, plus point splats of the car's segmented route, plus a camera that starts and ends exactly flat, all paced to the music.
2. **The media chain** (678–896): time-surface geometry plus analogue simulation plus transitions inside each medium (tape tear → orbit, CRT beam draws the donut shot, film frame-line roll → stadium, print ink flood → black page → type). The sound goes through the same machine as the picture.
3. **ZINDAGI as towers of time** (896–1222): type used as a time-window mask, then a z-buffered point relief with letter walls sampled from the footage, then a distance-transform opening into the next shot.
4. **The reel as a shelf** (1266–1343): every shot in the film at once as blocks, a sweep through them all with a rewind scrub of the song, then the first frame returns.

## Sound (`scripts/sound.py`)
The song is the clock. In the block view: low-pass plus a 41 Hz drone. Tape: wow and flutter as a real variable delay line, dropouts and HF loss on every tear, head-switch buzz. CRT: band-limit, soft clip, the 15,734 Hz line whine. Film: optical-track band-limit, 18 Hz claw clatter, hiss and crackle. Print: bit-crush, copier sweeps on kicks. The shelf sweep: the song ducks under the whole past played backward at 6–9×. Memory: the film's first frame comes back with the song's first moment, then a hard stop with only reverb left, then silence under the title.
**I cannot hear audio.** The mix was checked only by measurement: level per section, peak, NaNs, and the largest sample jumps. I have not listened to it.

## Process: render, review, rework
- v1: full render plus contact sheets. Defects found: a size jump entering and leaving the block (the face sits at depth tb×24, not 0); a dark seam where faces meet (antialiased masks darken each other); the same size jump at the letter relief (the plane at tb×12); relief off-centre; the car trace too weak, then too bright (it read as fire); halftone too dark.
- v2: cameras placed relative to the real time plane, splat footprints scaled to projected spacing (removed the see-through moiré in the letters), denser letter walls. Review found a new defect: huge transparent smears in the shelf, from my mask expansion on very thin face textures.
- v3: mask grown in screen space instead (dilate), block camera orbits the block's true centre, trace changed to a cold colour, print exposure normalised.
- Scripts from earlier versions were kept as `film_v1.py`, `film_v2_pre_review.py` and `view3d_v1.py`.

## Honest evaluation / known defects
- A faint dark seam still shows on one block edge around frames 600–660.
- One frame (840) shows the stadium clean before the print takes over (from the film-roll transition).
- The causeway rest before the shelf (1182–1266) is about 3.5 s of flat footage. It works as a breath, but it is the least inventive stretch.
- The halftone section is readable, but the green field makes it the murkiest part of the film.
- The shelf blocks get small by the end of the pull-back.
- Judged only from stills, contact sheets and measurements. I cannot watch the video in motion, so temporal problems like flicker, judder or the 18 fps cadence feel are unverified.
- Car segmentation is colour-difference based. The trace is approximate and includes some background pixels.

## Files
`scripts/vol.py` (time blocks), `now.py` (surface sampling, reels), `view3d.py` (block renderer), `music.py`, `prep.py` (subjects), `film.py` (the film), `sound.py`. The build data (`build/`, 3.9 GB of blocks plus frames) is regenerable and not in git.
