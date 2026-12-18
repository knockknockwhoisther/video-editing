# Phase 4: prototypes and evaluation

All prototypes are real renders (1920×1080, with the song on the film clock). They are in `prototypes/`. Every one is a range of the same timeline code, so an approved prototype *is* the production shot.

I cannot watch video. Each evaluation below is based on review sheets (every 2nd or 3rd frame) and full-frame stills of key frames.

| # | Moment | File | Verdict |
|---|---|---|---|
| P1 | Count-in: notebook page of seven windows → four frozen positions (५ ६ ७ ८) with notation → release on "one" | `P1_countin_release_v1.mp4` | **Kept, with fixes.** The structure works and is the film's signature. Fixes: window fragments ran past their shot boundaries (window i fell into a dark shot), so each window now has its own speed fitted to its shot. The paper mottling was too blotchy, so it was reduced. The spiral notation was off-centre (re-measured on a grid: well centre 2425,1375). Pale captions vanished on bright frames, so they got a soft ink shadow. The count label collided with the numeral's tail, so it moved to the caption line. |
| P2 | Pirouette: tracked ellipse on the spinning rear wheel → ring wipe (5 annular clock sweeps) onto the spiral ramp | `P2_pirouette_ringwipe_tour_v1.mp4` | **Kept.** The ring wipe reads as a graphic "tour" rather than a stock iris, because its rings sit where the ramp's real rings land. **Rejected element:** a world-anchored tyre *trail* on the doughnut. The ground homography worked, but the wheel moves too little in 22 frames, so the trail was a short jagged scribble. It was replaced by a tracked spinning ellipse. |
| P3 | Duet page: water wake and dust wake as two editorial panels, जल / धूल | `P3_duet_page_v1.mp4` | **Kept.** This is the clearest statement of the thesis. Both plumes trail to the left, so the rhyme is literal. |
| P4 | White → white: wake spray white-out into the car's dust white-out | `P4_white_to_white_v1_displacement_REJECTED.mp4` | **v1 rejected.** The noise-displacement "liquid" dissolve looked technically busy but cheap: a heat-haze ripple of procedural noise over the spray. v2 (in the final) is a luma-keyed dissolve with no warping, where the brightest parts of the dust replace the spray first. It is quieter and reads as one continuous white. |
| P5 | The floor (turf notation via ground homography), circuit trail, and the title behind the skyline | `P5_floor_circuit_skyline_title_v1.mp4` | **Kept, with fixes.** Turf ellipse: convincing, it stays on the grass as the camera moves. Circuit trail: too thin in v1, so it was thickened. Skyline title v1: too low (only the top half cleared the buildings), so it was raised. **Rejected before rendering:** text lying flat on the bay water. The planar track was solid (≥385 inliers per frame), but the near-water region leaves frame within ~1 s as the drone rises, and a colour-keyed sky matte stopped in the low-saturation haze (see `analysis/skymatte_check.jpg` history). It was replaced by an edge-based skyline matte. |

Also rejected during development: inpainted clean plates for the freeze parallax (`analysis/roto_check.jpg`). Telea inpainting smeared visibly. The final freezes scale the cut-out faster than the full background frame around the subject centre, so the subject always covers its own silhouette and no plate is needed.

Full-film 1080p proof with all v1 choices: `prototypes/FULL_v1_1080.mp4`.
