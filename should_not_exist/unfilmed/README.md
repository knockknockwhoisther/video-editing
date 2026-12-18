# UNFILMED: 21-second prototype

Concept 3 from `../CONCEPTS.md`, built from the Miami FPV source (frames 1150–1279, the rising aerial over the causeway).

**Watch:** `renders/UNFILMED_prototype_v2_1080p.mp4` (1920×1080, 23.976 fps, 21.0 s, H.264 Main 4.0). `v1` is kept as the earlier experiment.

## What is real data and what is designed
| Element | Source |
|---|---|
| The 3D world | Reconstructed from the footage. Camera poses: pycolmap SfM (CPU), all 130 frames registered, 31.9k sparse points, 0.89 px mean reprojection error. Density: 930k points from triangulating dense DIS optical flow between frames 8 apart, using the solved poses, then a density filter. No geometry was invented. |
| The glowing window | The original footage, placed on its own solved camera frustum, frame by frame |
| Colour vs grey | Occlusion-aware attention: the number of the 130 frames in which each point was the visible surface (z-buffer test per frame); median 66 |
| Hollow backs | Points seen from the side no camera looked at render as dark, empty grey. Their colour only exists on the side that was filmed. |
| Engraved numbers | That attention count for 34 sampled points. When the window passes again they count upwards. |
| The drone-shaped hole | Drawn at the solved camera centre: the one place the footage could never see. This is a designed graphic, not reconstructed data. |
| Sound | Only the source recording. It is read on the footage's own clock (backwards when the window travels backwards), level and brightness fall with distance from the footage camera, and there is silence inside the hole. |

## Timeline
| Film frames | Act |
|---|---|
| 0–59 | Inside: the original footage |
| 60–150 | Departure: we pull back behind the drone, the footage keeps flying, the window recedes into its own reconstruction |
| 150–300 | Swing round the side to behind the city |
| 300–420 | From behind: a hollow world; the window seen through the backs of the buildings |
| 420–470 | Fly to the camera's position and merge |
| 470–503 | The footage again; title |

## Honest assessment
- **Works:** the departure (the window becoming a lantern with projector lines), the window seen side-on as a slab, and the hollow reverse view. The idea reads without explanation.
- **Rough:**
  - The swing round (frames 216–234) turns too fast.
  - The merge at frame 468 has a visible jump (the inset window snaps to full frame).
  - The swing passes high over the scene's far edge, where the point cloud is sparse and blotchy.
  - No motion blur on the virtual camera.
- **Not done (vs the concept):**
  - No Gaussian splats: no GPU here, so these are point splats.
  - No car ghost-smear: the F1 car is not in this segment.
- **Limits:** I could not watch it in real time or listen to it. These judgements come from frame sheets and stills.

## Rebuild
`scripts/01_sfm.py` (~18 min CPU) → `02_dense.py` → `03_attention.py` → `04_film.py` (~5 min, 4 workers) → `05_sound.py` → ffmpeg command in the git log / below:
```
ffmpeg -framerate 24000/1001 -i build/frames/%05d.png -i build/sound.wav -c:v libx264 -profile:v main -level:v 4.0 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 256k -af loudnorm=I=-16:TP=-1.0 -shortest renders/UNFILMED_prototype_v2_1080p.mp4
```
