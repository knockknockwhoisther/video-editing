# NOW IS A SURFACE: V2

61.7 s · 1920×1080 · 23.976 fps · song "Zindagi Meri Dance Dance" from 1:30.58 to a hard stop at 2:30.6
Final: `renders/now_is_a_surface_V2.mp4`. First full render (kept for the record): `renders/now_is_a_surface_V2_r1.mp4`.

## What changed from V1
V1 showed time as a rectangular block floating in black. V2 makes time act on the world. There are no video cards and no 3D boxes of footage. Every image is made of pixels from the footage itself, placed in one lit 3D world.

## Systems (all in `scripts/`)
| system | what it does | used in |
|---|---|---|
| `depth.py` | Depth Anything V2 small (ONNX, CPU): per-frame depth, temporally smoothed | B, transition B |
| `matte.py` | BiRefNet-lite (ONNX): soft subject mattes. Small subjects are segmented in a crop around a trusted track. | A, B, C |
| `core.tsample` | per-pixel time sampling with DIS optical-flow motion-compensated interpolation (no blend ghosts) | all |
| `ground.py`, `world.py` | chained homographies (ORB + RANSAC, car excluded) turn the chase into one reconstructed ground plane. Each texel comes from the closest view. The plane is rendered exactly by ray–plane intersection. Unfilmed ground fades into haze. | A, C, D, E |
| `r3.py` | numba point renderer: z-buffer, world-position buffer, normals, cast shadows from a light-view depth map, SSAO, dusk sky and aerial perspective | A, C, D, E |
| `frag.py` | images as physical cards in 3D: per-card time, flow-driven motion, lighting, and anamorphic placement (cards line up into an image from exactly one viewpoint) | C, E |
| `look.py` | one grade: log-contrast tone curve, deep blacks, warm highlights and cool shadows, halation, grain | all |

## The film
- **B. The environment loses its present (0–325).** Each pixel's time lag comes from its depth. The drone flies forward, so the past is literally further away: the city recedes and the bridge exists twice, while the road keeps arriving. A slow wave of time runs through depth, on its own clock rather than the beat. A depth front then replaces the causeway with the skier's world, back to front, so the skier's water flows into the causeway's road. She stays in the present while the world around her lags.
- **A. Time becomes physical (325–695).** The shot opens as the original footage, reproduced exactly. Then the road the car crossed peels off the reconstructed lot. Each slice of the ribbon is that strip of road in the frame when the car was there: a 3D slit-scan, with the car repeated along the spine. It twists, rises and casts real shadows. Through the bass break, time decelerates to a stop and the ribbon loosens into its own samples.
- **C. The image rebuilds itself (695–908).** On the hit, the donut shot plays, then peels along an organic front driven by its spin flow. Each card slips into its own moment, revealing the road beneath. The car lifts off intact, then pours into the letters in reading order.
- **D. Typography becomes time (908–1127).** ZINDAGI is carved into the real road along the car's path. The walls are the road beyond each edge, folded down and aged: deeper means earlier. The floors are older road with time flowing along the reading direction. The camera discovers the word from directly above, then skims at grazing height over the trenches.
- **E. The impossible reveal (1127–1335).** The car's history rises out of the carved word. Time stops, and the rendered world becomes 8,160 cards at their true 3D depths. In the song's break, in silence, they fly to anamorphic positions. Because they are colour-matched to their destinations, the film's first frame is first assembled out of pieces of the world, then resolves exactly on the 146.31 s downbeat. The causeway continues in the present, the film stops hard on a downbeat, and the title plays in silence.

## Sound (`sound.py`)
The song follows the image's clock:
- **B:** a faint echo of the song's own past grows with the depth lag, a pressure sweep marks the depth front, and spray noise sits under the skier.
- **A:** a sub drone and an 8× time-stretched granular shadow of the song build as the ribbon rises.
- **Bass break:** the song tape-stops in step with the picture, followed by 0.8 s of digital silence.
- **C:** the song slams back with the hit, with paper-card flutter during the peel and landing ticks panned left to right in reading order.
- **D:** over the trenches, a comb filter colours the song like the inside of a slot.
- **E:** a riser, then a spectral freeze when time stops, then near-silence broken only by accelerating fragment ticks until the downbeat.
- **End:** a hard stop.

**I cannot hear audio.** The sound was checked by levels, peaks and NaN checks only.

## Process and QC
I can't watch video. Review was done from contact sheets, full-resolution stills, and frame-to-frame difference measurements. In the final render, large jumps occur only at the designed cuts (325, 695, 1440) and inside the deliberately fast anamorphic flight.

| render | problems found | fixes |
|---|---|---|
| r1 | a ghost duplicate of the skier (lagged frames contained her); dark borders where A starts; the car turning white in C (end of the shot is smoke); edge-on card dots; ground cards culled after the freeze; holes in the assembled frame; too much empty black sky | protection over her recent positions; edge fade off at the start of A; the car's cards take a clean moment; less curl; corrected near-clip; dusk sky |

During development I also caught and fixed:
- a mirrored word
- a degenerate top-down camera
- normals facing into the ground
- a confetti-like random explosion, replaced with coherent sheets
- a matte tracker that followed the barrier instead of the car

## Honest evaluation and known weaknesses
- **Strongest moments:**
  - the bridge existing twice (B, about 6 s)
  - the skier's water flowing into the causeway road (8.5 s)
  - the ribbon with the car repeated along its spine (A, about 20 s)
  - the intact car floating over the carved word, then pouring in (C, 35 s)
  - the grazing glide over the trenches (D)
  - the fragments assembling the opening frame (E, 55 s)
- **The reconstructed lot is a small island.** Wide shots show its edge dissolving into haze, which limits how far A and E can pull back. The climax build (E, 48–50 s) is still visually thinner than it should be: a ribbon over the word against dusk sky.
- **The peel in C (32–34 s)** forms a regular field of small tiles. It's deliberate geometry, not aliasing, but it's busy.
- **The ribbon and trench walls are point splats.** Up close they soften, and some faint stepping is visible.
- **Cuts:** B to A is a hard cut on a downbeat, and A to C is a hard cut on the hit. Both are designed, but they aren't continuous transformations.
- **Unverified:** I did not watch the film in motion or listen to the mix. Temporal smoothness is inferred from difference measurements only.
- **No motorcycle:** the source contains none. The F1 car stands in for it in Sequence A.

Build data (`build/`, depth, mattes, flows, frames) and models (`models/`, about 320 MB) are regenerable and kept out of git.
