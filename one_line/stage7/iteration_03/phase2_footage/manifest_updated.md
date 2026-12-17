# ONE LINE — Source-footage manifest (updated after Phase 2 replacement)

> **Update, Phase 2:** all 14 shots now resolve through the media registry (`one_line/media/registry.json`) to `MEDIA_SRC_1080` = `source/footage/superbike_footage_1920x804.mp4` with a +1/24 s offset. Trims, source timing, framing, tracking, masks and geometry are unchanged. The original file remains registered as `MEDIA_SRC` (backup and revert target). In the tables below, "Enlargement now" still describes the 640 file Iteration 2C used; the "With upload" column is the figure that now applies. The Phase 1 text below is kept as written.

---

# (Phase 1 text)

Reference version: **Iteration 2C** (`stage7/iteration_02c_precision`, live code `film7/`). Nothing in the film, its code or earlier iterations was changed for this audit. Everything here comes from the project's own code and from **instrumented runs of the 2C timeline**: all 750 frames were rendered with every footage read and every image draw logged, then a third pass sampled on-screen magnification on a 9×9 grid over each image (every 3rd frame). Scripts and raw logs: `trace_footage.py`, `trace_visible.py`, `trace_mag.py`, `build_manifest.py`, `logs/`.

## 0. The short version

- **The whole film uses ONE video file**: `source/footage/superbike_footage_640x268.mp4` (640×268, 24 fps, 15:13, H.264 Main, 215 kb/s). The project cuts **14 shots** out of it, identified in the code by their source-time windows. Those 14 shots are the replaceable assets. Each one is reused across 2 to 6 sequences, 1 to 5 times.
- **Your upload is the same footage at 3× the resolution**: `15 Minutes of Raw Superbike Racing - 48FILMZ (1080p, h264).mp4` (1920×804, 24 fps, 15:13, H.264 High, 1.78 Mb/s). Same aspect ratio to the pixel (2.388:1), same colour standard (BT.709), and the audio is the same recording.
  - **One difference: it runs exactly one frame later** (+1/24 s = 41.7 ms). I measured this on picture at 8 points across the 15 minutes and on audio at 3 points; the offset is constant. The replacement must apply it, or every clip would be one frame off.
- **It is a real improvement, not an upscale.** 15–38% of the upload's detail lies beyond what the 640 file can hold, and numbers, logos, visors and helmet graphics become legible (`sheets/crops_old_vs_new_*.jpg`). With it, most uses in the film drop from enlarged to native or below (`sheets/timeline_640_vs_1920.png`).
- **What it cannot fix on its own:**
  - the S6–S7 hero shot stays enlarged 2.3–3.3×, because filling a 9:16 frame with a 2.39:1 shot needs at least 2.39× even from 1080p;
  - several clips are frozen for long stretches because their source windows run out (a code issue, fixable with any file);
  - the 649.6 s and 617.6 s shots are motion-blurred in the camera original;
  - the upload is a web encode (1.78 Mb/s), and three shots show some blocking.
- **I have not applied the replacement.** As the brief asks, I've stopped for your review of the manifest.

## Sequences (reel time)

| Seq | Name | Reel s |
|---|---|---|
| S1 | THE PAGE | 0.00–4.88 |
| S2 | THE FLOOR | 4.88–7.33 |
| S3 | THE VISOR | 7.33–9.77 |
| S4 | THE CORRIDOR | 9.77–12.82 |
| S5 | THE WORD (THROTTLE, TIME RELIEF tail) | 12.82–17.09 |
| S6 | THE COUNTER | 17.09–18.93 |
| S7 | THE MARK (CUT) | 18.93–21.98 |
| S8 | THE LOCK (one-stroke slate) | 21.98–25.00 — no footage |

## 1.1 Source media

| Media ID | File (exact path) | Resolution | Frame rate | Duration | Codec / format | Bitrate | Role |
|---|---|---|---|---|---|---|---|
| `MEDIA_SRC` | `/home/user/superbike_project/source/footage/superbike_footage_640x268.mp4` | 640×268 | 24 (CFR) | 913.0 s (15:13) | H.264 Main, yuv420p, BT.709, MP4; AAC 128k stereo | 215 kb/s | the only video source. Loaded by `scripts/sb/core.py` (`SRC`) through `concepts/_lib/cx.py:src_u8` and `_lib/ol.py:frame(a, z, t)` |
| *(candidate)* `MEDIA_SRC_1080` | `/mnt/user-data/uploads/11fe05d3-…/15 Minutes of Raw Superbike Racing - 48FILMZ (1080p, h264).mp4` | 1920×804 | 24 (CFR) | 913.0 s | H.264 High, yuv420p, BT.709, MP4; AAC 128k 44.1 kHz | 1.78 Mb/s | same footage, +1 frame; not yet in the project |

All 14 shots below come from `MEDIA_SRC`. Every footage read goes through one function (`ol.frame` → `cx.src_u8` → `core.Clip`), decoded at the native 24 fps. The motion-interpolated 96 fps path exists in `core.py`, but the trace shows the film never uses it.

**How footage is used, in general.** Every shot is graded before use: `ol.grade_red` (warm monochrome that keeps reds) on the page, floor and mark; `corridor.grade_black` in the black world; `exp_c.grade` on the type. It is then drawn as a texture on a plane in 3D (`ol.PlaneImage`, with a perspective homography by Skia) or on the front face of extruded type and prints (`ol.Extruded`). The S4 and S5 glass floor reflects every footage plane drawn above it.

### Manifest (one row per asset)

| Asset ID | Current source | Resolution | Frame rate | Used in | Timeline positions (reel s, on screen) | Replacement status |
|---|---|---|---|---|---|---|
| `SHOT_043.6-048.4` | `superbike_footage_640x268.mp4` @ 43.6–48.4 s (4.8 s); code: corridor.WALL_CLIPS[3]; exp_c.CLIPS[2] (typeworld); sky7.HT_CLIP (defined, not used by sky F) | 640×268 | 24 | S3, S4, S5, S6 | 9.00–12.93; 14.67–18.93 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_112.0-116.8` | `superbike_footage_640x268.mp4` @ 112.0–116.8 s (4.8 s); code: corridor.EXIT_L, corridor.EXIT_R (also via crest7); exp_c.CLIPS[7] (typeworld) | 640×268 | 24 | S3, S4, S5, S6 | 9.00–13.47; 15.43–16.50; 17.50–18.93 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_127.6-131.2` | `superbike_footage_640x268.mp4` @ 127.6–131.2 s (3.6 s); code: paper.FIGS[6]; corridor.WALL_CLIPS[9] | 640×268 | 24 | S2, S3, S4, S5 | 5.07–8.07; 8.17–10.30; 10.70–12.93 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_244.0-248.6` | `superbike_footage_640x268.mp4` @ 244.0–248.6 s (4.6 s); code: paper.FIGS[5]; corridor.WALL_CLIPS[2]; exp_c.CLIPS[0], CLIPS[1] | 640×268 | 24 | S2, S3, S4, S5, S6 | 5.07–7.73; 7.83–12.93; 14.07–17.23; 17.50–18.93 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_279.2-281.6` | `superbike_footage_640x268.mp4` @ 279.2–281.6 s (2.4 s); code: paper.FIGS[0] | 640×268 | 24 | S1, S2, S3 | 4.87–6.97; 7.03–9.80 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_449.4-450.0` | `superbike_footage_640x268.mp4` @ 449.4–450.0 s (0.6 s); code: paper.FIGS[7]; corridor.WALL_CLIPS[8]; exp_c.CLIPS[3]; exp_d.FOOT['C'] | 640×268 | 24 | S2, S3, S4, S5, S6, S7 | 5.10–8.23; 8.40–12.93; 14.83–18.93; 20.93–21.90 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_488.0-490.6` | `superbike_footage_640x268.mp4` @ 488.0–490.6 s (2.6 s); code: mark.HERO (used by mark, forge7, cut7); typeworld.FINAL; corridor.WALL_CLIPS[0] | 640×268 | 24 | S3, S4, S5, S6, S7 | 9.00–12.93; 16.20–21.90 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_617.6-622.0` | `superbike_footage_640x268.mp4` @ 617.6–622.0 s (4.4 s); code: paper.FIGS[1]; corridor.WALL_CLIPS[6]; exp_c.CLIPS[6] | 640×268 | 24 | S2, S3, S4, S5, S6 | 5.03–7.17; 7.23–12.93; 15.27–16.60; 17.50–18.93 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_630.0-636.0` | `superbike_footage_640x268.mp4` @ 630.0–636.0 s (6.0 s); code: paper.FIGS[3]; corridor.WALL_CLIPS[1]; exp_c.CLIPS[4]; exp_d.FOOT['A'] | 640×268 | 24 | S2, S3, S4, S5, S6, S7 | 5.07–7.47; 7.50–12.93; 14.97–18.93; 20.97–21.90 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_649.6-650.6` | `superbike_footage_640x268.mp4` @ 649.6–650.6 s (1.0 s); code: corridor.WALL_CLIPS[7] | 640×268 | 24 | S3, S4, S5 | 9.00–12.93 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_664.8-672.0` | `superbike_footage_640x268.mp4` @ 664.8–672.0 s (7.2 s); code: exp_a.SA, exp_a.SZ (page photo, loupe, insets, bike matte; tracking data trk666_*) | 640×268 | 24 | S1, S2 | 0.00–4.73; 6.00–6.50 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_666.0-674.0` | `superbike_footage_640x268.mp4` @ 666.0–674.0 s (8.0 s); code: paper.FIGS[2]; corridor.WALL_CLIPS[4]; exp_d.FOOT['D'] | 640×268 | 24 | S2, S3, S4, S5, S7 | 5.03–7.37; 7.40–12.93; 20.87–21.90 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_719.0-724.4` | `superbike_footage_640x268.mp4` @ 719.0–724.4 s (5.4 s); code: exp_b.CLIP_P = portal.CLIP_P (FIG. 10 / visor portal) | 640×268 | 24 | S2, S3 | 5.10–9.80 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |
| `SHOT_753.4-754.6` | `superbike_footage_640x268.mp4` @ 753.4–754.6 s (1.2 s); code: paper.FIGS[4]; corridor.WALL_CLIPS[5]; exp_c.CLIPS[5]; exp_d.FOOT['B'] | 640×268 | 24 | S2, S3, S4, S5, S6, S7 | 5.07–7.60; 7.67–12.93; 15.13–17.27; 17.50–18.93; 20.83–21.90 | **Replaced** → `MEDIA_SRC_1080` 1920×804, offset +1 frame; trims and timing unchanged |

Codes used for transforms in the detail tables:
- **plane**: texture on a 3D image plane (perspective).
- **extruded**: front face of extruded 3D type or prints.
- **masked**: clipped by a path (glyph, cut region, logo piece, loupe circle).
- **cropped**: an enlarged sub-region.
- **tracked**: positioned by tracking data.
- **reflection**: mirrored in the glass floor.

All "cover" framing (`wl.cover_rect(640, 268, …)`) depends only on the aspect ratio, which is identical in the upload.

### Detail: every use of every asset

"Enlargement" means screen pixels per source pixel at 1080×1920, measured on a 9×9 grid over the visible part of the image: the median over the shot's on-screen time, the 90th percentile, and the peak (98th percentile of grid maxima). Above 1× the source is enlarged beyond its native resolution. "With upload" is the same figure divided by 3. "Held frames" counts consecutive output frames that show the identical source frame, because the clip has run past the end of its window and freezes.

#### `SHOT_043.6-048.4`  (corridor.WALL_CLIPS[3]; exp_c.CLIPS[2] (typeworld); sky7.HT_CLIP (defined, not used by sky F))

Quality probe: extra detail in upload 0.241, blockiness old 1.001 / upload 1.052.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 45.6–48.19 | 0.5× / 0.78× / 2.12× | 0.17× / 0.26× / 0.71× | 10% | 23 of 118 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 14.67–18.93 | 46.01–48.4 | 1.77× / 5.78× / 12.02× | 0.59× / 1.93× / 4.01× | 100% | 47 of 128 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 14.77–17.33; 17.50–18.93 | 46.11–48.4 | 1.92× / 3.71× / 5.88× | 0.64× / 1.24× / 1.96× | 22% | 42 of 120 |

#### `SHOT_112.0-116.8`  (corridor.EXIT_L, corridor.EXIT_R (also via crest7); exp_c.CLIPS[7] (typeworld))

Quality probe: extra detail in upload 0.19, blockiness old 1.025 / upload 1.118.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `corridor.py:117` | S4 exit window (portrait, left: one rider) | S3 S4 | 9.00–12.43 | 112.6–114.97 | 1.37× / 4.38× / 6.49× | 0.46× / 1.46× / 2.16× | 90% | 23 of 103 |
| `crest7.py:157` | S4-S5 TIME RELIEF: exit window under the staircase (left half) | S4 S5 | 12.43–13.47 | 114.93–115.61 | 2.54× / 6.7× / 12.42× | 0.85× / 2.23× / 4.14× | 96% | 0 of 31 |
| `crest7.py:160` | S4-S5 TIME RELIEF: exit window under the staircase (right half) | S4 S5 | 12.43–13.47 | 116.18–116.67 | 2.72× / 7.2× / 13.78× | 0.91× / 2.4× / 4.59× | 100% | 1 of 31 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 15.43–16.47; 17.50–18.93 | 114.01–116.8 | 0.14× / 0.27× / 0.66× | 0.05× / 0.09× / 0.22× | 2% | 10 of 74 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 15.47–16.50; 17.50–18.93 | 114.04–116.8 | 0.11× / 0.22× / 0.53× | 0.04× / 0.07× / 0.18× | 2% | 10 of 74 |

#### `SHOT_127.6-131.2`  (paper.FIGS[6]; corridor.WALL_CLIPS[9])

Quality probe: extra detail in upload 0.253, blockiness old 1.08 / upload 1.221.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.07–8.07; 8.17–9.80 | 129.0–131.07 | 0.23× / 0.86× / 2.28× | 0.08× / 0.29× / 0.76× | 6% | 72 of 139 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–10.30; 10.70–12.93 | 129.0–131.2 | 0.36× / 0.85× / 2.85× | 0.12× / 0.28× / 0.95× | 9% | 39 of 106 |

#### `SHOT_244.0-248.6`  (paper.FIGS[5]; corridor.WALL_CLIPS[2]; exp_c.CLIPS[0], CLIPS[1])

Quality probe: extra detail in upload 0.203, blockiness old 1.04 / upload 1.106.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.07–7.73; 7.83–9.80 | 245.6–247.8 | 0.24× / 0.84× / 1.89× | 0.08× / 0.28× / 0.63× | 4% | 68 of 139 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 245.2–247.79 | 0.31× / 0.81× / 2.63× | 0.1× / 0.27× / 0.88× | 8% | 23 of 118 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 14.07–17.23; 17.50–18.93 | 245.01–248.6 | 1.63× / 2.87× / 6.12× | 0.54× / 0.96× / 2.04× | 19% | 34 of 138 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 14.37–17.23; 17.50–18.93 | 245.3–248.6 | 1.61× / 2.78× / 4.84× | 0.54× / 0.93× / 1.61× | 14% | 34 of 129 |

#### `SHOT_279.2-281.6`  (paper.FIGS[0])

Quality probe: extra detail in upload 0.378, blockiness old 1.031 / upload 1.05.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S1 S2 S3 | 4.87–6.97; 7.03–9.80 | 280.3–281.6 | 0.71× / 1.93× / 2.03× | 0.24× / 0.64× / 0.68× | 6% | 100 of 146 |

#### `SHOT_449.4-450.0`  (paper.FIGS[7]; corridor.WALL_CLIPS[8]; exp_c.CLIPS[3]; exp_d.FOOT['C'])

Quality probe: extra detail in upload 0.264, blockiness old 1.067 / upload 1.107.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.10–8.23; 8.40–9.80 | 449.4–450.0 | 0.22× / 0.63× / 2.09× | 0.07× / 0.21× / 0.7× | 5% | 117 of 136 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 449.4–450.0 | 0.31× / 0.97× / 3.72× | 0.1× / 0.32× / 1.24× | 7% | 95 of 118 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 14.83–18.93 | 449.47–450.0 | 1.75× / 6.06× / 12.49× | 0.58× / 2.02× / 4.16× | 100% | 104 of 123 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 14.93–17.33; 17.50–18.93 | 449.56–450.0 | 1.68× / 3.9× / 6.12× | 0.56× / 1.3× / 2.04× | 30% | 98 of 115 |
| `cut7.py:304` | S7 the four logo pieces as footage prints (each its own clip) | S7 | 20.93–21.90 | 449.76–450.0 | 0.46× / 0.51× / 0.56× | 0.15× / 0.17× / 0.19× | 2% | 18 of 29 |

#### `SHOT_488.0-490.6`  (mark.HERO (used by mark, forge7, cut7); typeworld.FINAL; corridor.WALL_CLIPS[0])

Quality probe: extra detail in upload 0.265, blockiness old 1.024 / upload 1.071.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 488.4–490.6 | 0.21× / 1.01× / 3.01× | 0.07× / 0.34× / 1.0× | 8% | 39 of 118 |
| `typeworld.py:261` | S5-S6 the next racing shot seen through the counter, then full frame | S5 S6 | 16.20–18.93 | 488.09–489.99 | 3.16× / 6.87× / 7.14× | 1.05× / 2.29× / 2.38× | 100% | 0 of 82 |
| `mark.py:144` | S6-S7 full-frame hero plate at the C->D seam | S7 | 18.93–19.27 | 490.0–490.21 | 7.16× / 7.16× / 7.16× | 2.39× / 2.39× / 2.39× | 100% | 0 of 10 |
| `cut7.py:262` | S7 CUT: lifted / slipped cut regions | S7 | 19.23–20.73 | 490.21–490.57 | 7.42× / 8.16× / 10.18× | 2.47× / 2.72× / 3.39× | 100% | 28 of 45 |
| `cut7.py:252` | S7 CUT: full-frame hero plate, region being cut | S7 | 19.23–20.73 | 490.21–490.57 | 7.42× / 8.16× / 10.16× | 2.47× / 2.72× / 3.39× | 100% | 28 of 45 |
| `cut7.py:253` | S7 CUT: full-frame hero plate, remainder | S7 | 19.23–20.73 | 490.21–490.57 | 7.42× / 8.16× / 10.16× | 2.47× / 2.72× / 3.39× | 100% | 28 of 45 |
| `cut7.py:277` | S7 CUT: release (falling off-cuts) | S7 | 20.67–20.80 | 490.57–490.57 | 8.43× / 8.44× / 10.38× | 2.81× / 2.81× / 3.46× | 100% | 3 of 4 |
| `cut7.py:283` | S7 CUT: falling pieces / separating prints | S7 | 20.70–21.50 | 490.57–490.57 | 5.62× / 7.46× / 11.47× | 1.87× / 2.49× / 3.82× | 100% | 23 of 24 |
| `mark.py:263` | S7 pieces drawn as extruded prints (footage face) | S7 | 20.70–21.87 | 490.57–490.57 | 7.44× / 9.77× / 12.79× | 2.48× / 3.26× / 4.26× | 100% | 34 of 35 |
| `cut7.py:297` | S7 CUT: separating prints (dimmed) | S7 | 20.70–20.90; 21.87–21.90 | 490.57–490.57 | 7.87× / 8.44× / 12.2× | 2.62× / 2.81× / 4.07× | 100% | 5 of 7 |

#### `SHOT_617.6-622.0`  (paper.FIGS[1]; corridor.WALL_CLIPS[6]; exp_c.CLIPS[6])

Quality probe: extra detail in upload 0.181, blockiness old 1.214 / upload 1.274.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.03–7.17; 7.23–9.80 | 619.4–622.0 | 0.42× / 1.12× / 2.2× | 0.14× / 0.37× / 0.73× | 5% | 54 of 141 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 619.3–621.89 | 0.42× / 1.29× / 4.22× | 0.14× / 0.43× / 1.41× | 22% | 23 of 118 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 15.27–16.57; 17.50–18.93 | 619.61–622.0 | 0.17× / 0.58× / 1.2× | 0.06× / 0.19× / 0.4× | 4% | 28 of 82 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 15.30–16.60; 17.50–18.93 | 619.64–622.0 | 0.15× / 0.49× / 1.1× | 0.05× / 0.16× / 0.37× | 4% | 28 of 82 |

#### `SHOT_630.0-636.0`  (paper.FIGS[3]; corridor.WALL_CLIPS[1]; exp_c.CLIPS[4]; exp_d.FOOT['A'])

Quality probe: extra detail in upload 0.153, blockiness old 1.067 / upload 1.069.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.07–7.47; 7.50–9.80 | 632.0–635.85 | 0.3× / 1.0× / 2.54× | 0.1× / 0.33× / 0.85× | 7% | 13 of 141 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 632.4–634.99 | 0.31× / 0.86× / 4.01× | 0.1× / 0.29× / 1.34× | 11% | 23 of 118 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 14.97–18.93 | 632.61–636.0 | 1.8× / 5.89× / 12.1× | 0.6× / 1.96× / 4.03× | 100% | 4 of 119 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 15.00–17.33; 17.50–18.93 | 632.64–636.0 | 1.14× / 3.69× / 5.8× | 0.38× / 1.23× / 1.93× | 22% | 4 of 113 |
| `cut7.py:304` | S7 the four logo pieces as footage prints (each its own clip) | S7 | 20.97–21.90 | 632.3–633.01 | 0.83× / 1.03× / 1.38× | 0.28× / 0.34× / 0.46× | 10% | 0 of 28 |

#### `SHOT_649.6-650.6`  (corridor.WALL_CLIPS[7])

Quality probe: extra detail in upload 0.296, blockiness old 1.212 / upload 1.424.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 649.7–650.6 | 0.34× / 1.76× / 3.95× | 0.11× / 0.59× / 1.32× | 28% | 85 of 118 |

#### `SHOT_664.8-672.0`  (exp_a.SA, exp_a.SZ (page photo, loupe, insets, bike matte; tracking data trk666_*))

Quality probe: extra detail in upload 0.26, blockiness old 1.05 / upload 1.022.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:272` | S1 page photograph FIG. 1 (flat image plane on the page; dive camera) | S1 S2 | 0.00–4.73; 6.00–6.50 | 665.3–672.0 | 2.36× / 2.62× / 2.63× | 0.79× / 0.87× / 0.88× | 37% | 23 of 157 |
| `paper.py:275` | S1 bike cut-out (matte vs clean plate) re-laid over the line | S1 | 0.63–3.77 | 665.32–668.98 | 2.44× / 2.63× / 2.63× | 0.81× / 0.88× / 0.88× | 37% | 0 of 94 |
| `page7.py:121` | S1 loupe: magnified crop following the tracked contact patch | S1 | 0.63–4.13 | 665.33–669.42 | 5.19× / 5.52× / 5.53× | 1.73× / 1.84× / 1.84× | 76% | 0 of 105 |
| `page7.py:201` | S1 frame-by-frame insets (cropped enlargements on elbow leaders) | S1 | 1.47–1.60; 2.10–2.23; 2.70–2.83; 3.30–3.43 | 666.02–668.18 | 2.64× / 2.69× / 2.69× | 0.88× / 0.9× / 0.9× | 36% | 12 of 16 |

#### `SHOT_666.0-674.0`  (paper.FIGS[2]; corridor.WALL_CLIPS[4]; exp_d.FOOT['D'])

Quality probe: extra detail in upload 0.218, blockiness old 1.054 / upload 1.027.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.03–7.37; 7.40–9.80 | 667.0–670.99 | 0.34× / 1.19× / 2.25× | 0.11× / 0.4× / 0.75× | 4% | 9 of 142 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–9.70; 9.77–12.93 | 669.6–672.19 | 0.24× / 0.74× / 1.83× | 0.08× / 0.25× / 0.61× | 7% | 20 of 116 |
| `cut7.py:304` | S7 the four logo pieces as footage prints (each its own clip) | S7 | 20.87–21.90 | 670.22–671.01 | 0.78× / 0.81× / 1.01× | 0.26× / 0.27× / 0.34× | 6% | 0 of 31 |

#### `SHOT_719.0-724.4`  (exp_b.CLIP_P = portal.CLIP_P (FIG. 10 / visor portal))

Quality probe: extra detail in upload 0.217, blockiness old 1.05 / upload 1.127.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:307` | S2-S3 FIG. 10 panel -> visor portal (camera dives through it) | S2 S3 | 5.10–9.80 | 720.9–722.3 | 0.31× / 2.16× / 7.02× | 0.1× / 0.72× / 2.34× | 100% | 67 of 141 |

#### `SHOT_753.4-754.6`  (paper.FIGS[4]; corridor.WALL_CLIPS[5]; exp_c.CLIPS[5]; exp_d.FOOT['B'])

Quality probe: extra detail in upload 0.214, blockiness old 1.061 / upload 1.165.

| Use (code site) | What it is | Seq | On screen (reel s) | Source t used | Enlargement now: median / p90 / peak | With upload | Max share of frame | Held (frozen) frames |
|---|---|---|---|---|---|---|---|---|
| `paper.py:248` | S1-S3 standing figure panels on the paper floor (perspective image planes) | S2 S3 | 5.07–7.60; 7.67–9.80 | 753.5–754.6 | 0.25× / 0.7× / 2.06× | 0.08× / 0.23× / 0.69× | 6% | 103 of 140 |
| `corridor.py:137` | S4 corridor walls (perspective image planes, black world) | S3 S4 S5 | 9.00–12.93 | 753.5–754.6 | 0.29× / 2.03× / 5.43× | 0.1× / 0.68× / 1.81× | 5% | 77 of 118 |
| `corridor_frame.py:17` | S5 THROTTLE letters: footage faces on extruded type + glass-floor reflection | S5 S6 | 15.13–17.23; 17.50–18.93 | 753.61–754.6 | 0.62× / 2.27× / 2.79× | 0.21× / 0.76× / 0.93× | 9% | 71 of 106 |
| `corridor_frame.py:18` | S5 THROTTLE letters: footage faces on extruded type (main pass) | S5 S6 | 15.17–17.27; 17.50–18.93 | 753.64–754.6 | 0.65× / 2.81× / 3.81× | 0.22× / 0.94× / 1.27× | 9% | 72 of 106 |
| `cut7.py:304` | S7 the four logo pieces as footage prints (each its own clip) | S7 | 20.83–21.90 | 753.78–754.6 | 0.65× / 0.75× / 0.91× | 0.22× / 0.25× / 0.3× | 5% | 0 of 32 |

## 1.1b Other source assets and data derived from the footage

| ID | Exact path | Specs | Where used | Replacement notes |
|---|---|---|---|---|
| `FOOTAGE_AUDIO` | audio track of `MEDIA_SRC` | AAC 128k stereo | engine beds in the 2C mix, `film7/sound7.py` `s.eng(...)` lines 154, 186, 189, 190, 199, 258, 265, at source times 665.30, 667.0, 720.9, 722.15, 112.6, 632.6 and about 489.0 s | The upload's audio is the same recording: correlation 0.94–0.97, +41.6 ms. Swapping it changes timing only, not sound quality. Real engine recordings are part of Phase 4. |
| `PLATE_666` | `one_line/graphics/plate_666.png` | 640×268 RGB, clean plate of the static S1 shot | `exp_a.bike_rgba`: the bike is cut out against this plate so the red line runs *under* the bike (S1, 0.63–3.77 s) | **Must be rebuilt at 1920×804** from the upload. The matte code (`exp_a.py:180–196`: thresholds and 3/9 px morphology kernels) is tuned in 640 px and must be scaled. No script for the plate was kept; I would regenerate it and document how. |
| `TRK666_TYRE` / `TRK666_TYRE_BACK` | `one_line/graphics/trk666_tyre.json`, `trk666_tyre_back.json` | CSRT tracks (t, cx, cy, w, h) in **640×268 px** | the S1 racing line (`exp_a.contact`), loupe position, inset crops, matte box | Times need the +1 frame offset. Coordinates are either scaled ×3 exactly (preserves the current line pixel for pixel) or re-tracked at 1920 for sub-pixel accuracy. Re-tracking would slightly change the line's shape; scaling would not. |
| `TRK666_HELMET`, `TRK720_HELMET` | `one_line/graphics/…json` | CSRT tracks | not used by the 2C film (only by the experiment modules) | none |
| `LOGO_SRC` | `/home/user/superbike_project/source/logo/logo_original.jpg` | 736×736 JPEG | traced into vector outlines (`cx.logo_contours`) for S7 pieces, the S7 lock and the S8 slate | Not video, but a source the film depends on. A vector original (SVG/PDF) of the mark would make the S7/S8 edges exact rather than traced from a JPEG. |
| `MUSIC_SRC` | `/home/user/superbike_project/source/audio/gangsta_gangsta.mp3` | 44.1 kHz stereo, 192 kb/s MP3, 5:37 | music bed; reel 0 = song 6.862 s | Phase 4 |

## 1.2 Footage quality audit

### A. Enlarged beyond native resolution, with the current 640×268 file
Visual importance first. Figures are median / p90 enlargement while on screen; the full figures are in the detail tables and `sheets/timeline_shots_magnification_640.png`.

| Rank | Asset | Where | Now | With upload | Why it matters |
|---|---|---|---|---|---|
| 1 | `SHOT_488.0-490.6` (HERO) | S6 counter → S7 CUT → separating pieces, 16.20–21.90 | median 3.2–7.4×, p90 6.9–9.8×, full frame for 5.7 s | median 1.1–2.5×, p90 2.3–3.3× | The climax. It fills the whole portrait frame, so it is the softest thing in the film (`sheets/2C_softness_evidence_1to1.jpg`, 18.3 s and 19.6 s). The source window also ends, so it is a **frozen frame from 19.74 s to 21.9 s** while the camera and pieces move. The shot continues in the source to 491.88 s, so about 1.3 s more real motion is available. |
| 2 | `SHOT_664.8-672.0` | S1 page photo, loupe, frame insets, bike cut-out, 0–4.73 s | photo 2.4×; loupe 5.2–5.5×; insets 2.7× | 0.8× / 1.7–1.8× / 0.9× | The opening image and first impression. The loupe is the most enlarged element in S1. Also carries the plate, matte and tracking dependencies. |
| 3 | `SHOT_112.0-116.8` | S4 exit window, 9.0–12.43; TIME RELIEF window under the staircase, 12.43–13.47 | median 1.4–2.7×, p90 4.4–7.2×, almost full frame | median 0.5–0.9×, p90 1.5–2.4× | The TIME RELIEF centrepiece. The slow motion holds it on screen, so softness reads clearly (13.0 s crop). |
| 4 | THROTTLE letter faces: `SHOT_043.6`, `SHOT_449.4`, `SHOT_630.0`, `SHOT_244.0` | S5–S6 footage-faced extruded letters, 14.07–18.93 | median 1.6–1.9×, p90 2.8–6.1× as the camera passes the faces | 0.5–0.6× / 0.9–2.0× | Each letter face fills the frame briefly (16.3 s crop). |
| 5 | `SHOT_719.0-724.4` | S2–S3 FIG. 10 panel → visor portal dive, 5.10–9.80 | 0.3× / 2.2× (peak 7×) | 0.1× / 0.7× (peak 2.3×) | Enlarged only during the dive through the visor. |
| 6 | Floor figures and corridor walls (10 shots) | S2–S5, 5.0–12.93 | mostly ≤1×, p90 0.7–2.0× | ≤0.7× | Small on screen, already adequate. See note C on aliasing. |

### B. Visibly soft or pixelated now
Taken from the 1:1 crops of the delivered 2C film (`sheets/2C_softness_evidence_1to1.jpg`):
- S6 counter → full frame (18.3 s): smeared, no edges on the rider.
- S7 CUT hero plate (19.6 s): soft. The crisp vector cut lines over it make the softness more obvious.
- S7 separating prints (21.2 s): soft and frozen.
- TIME RELIEF window (13.0 s): soft and blocky.
- The S1 loupe and the THROTTLE letter faces: soft. The exit window (11.6 s) is acceptable while it is small.

### C. Detail lost in perspective transforms
- Most enlargement happens when the camera passes close to a footage plane: the portal dive, the THROTTLE letters and the counter, with peaks of 6–14× at 640. The upload cuts all of these by 3×.
- **The opposite risk.** Footage planes seen small or edge-on (corridor walls, floor figures, distant letters) are drawn at 0.2–0.7× today. With a 3× larger source the same planes would be drawn at 0.07–0.25×, and Skia's sampler (`SAMPLE_LIN` / `SAMPLE_CUBIC`, no mipmaps) can then shimmer and alias. **The replacement must add mipmapped or pre-reduced sampling for planes below 1×.** Otherwise the higher resolution could make the corridor look worse in motion. I will test this in motion in Phase 2, not assume it.

### D. Compression artefacts
8×8 block-edge excess, where 1.00 means no blocking and above about 1.25 blocking is visible when enlarged (`quality_metrics.json`):
- Current file: mostly 1.00–1.08. It is soft rather than blocky. The worst are 617.6 (1.21) and 649.6 (1.21).
- The upload, at its native size: 649.6 (**1.42**), 617.6 (**1.27**), 127.6 (1.22), 753.4 (1.17). The rest are 1.02–1.13. The upload is a web-distribution encode at about 0.05 bits per pixel. Fast-panning shots break up, and those blocks would be visible wherever such a shot is enlarged above about 1.5×. In 2C none of these four shots is enlarged that much for long, so it is acceptable here.

### E. Problems a new file will not fix
1. **Frozen footage.** Clips run past the end of their source windows (`held frames` column):
   - the HERO in S7 (19.74–21.9 s);
   - `SHOT_449.4-450.0`, a window only 0.6 s long, frozen for most of its screen time: floor figure 117/136 frames, THROTTLE letter 104/123, corridor wall 95/118, S7 piece 18/29;
   - `SHOT_279.2-281.6` (figure, 100/146), `SHOT_753.4-754.6` (letters 71/106, figure 103/140) and `SHOT_649.6-650.6` (wall 85/118).

   I checked camera cuts in the source: in every case the same shot continues past the window (by 0.6 s to over 4 s). So the windows can be extended without crossing a cut. This is a timing decision, and I will propose it in the next iteration rather than change it silently.
2. **Motion blur in the original camera footage**: `SHOT_649.6-650.6` (a fast pan, upload barely sharper; detail 0.30 but blur-limited) and `SHOT_617.6-622.0` (`sharp_new` measured lower than the old file because of motion blur).
3. **Structural enlargement of the hero shot.** A 2.39:1 shot filling a 9:16 frame is cropped to about 42% of its width and enlarged at least 2.39× from 1920×804. Only a higher-resolution master (a 4K 3840×1608 version would give about 1.2×) or a different framing (not full frame) avoids this.

### F. Already sharp enough
At or below native with the current file, and simply better with the upload; low priority:
- the corridor walls overall;
- the floor figure panels;
- the S7 logo-piece prints of `SHOT_630.0`, `SHOT_666.0`, `SHOT_753.4` and `SHOT_449.4` (0.5–0.8×);
- `SHOT_127.6-131.2`, `SHOT_617.6-622.0` and `SHOT_649.6-650.6`, which are small on screen.

### Replacement priority (visual importance × enlargement × screen time)
1. `SHOT_488.0-490.6` HERO (S6–S7)
2. `SHOT_664.8-672.0` (S1)
3. `SHOT_112.0-116.8` (S4 exit, TIME RELIEF)
4. the THROTTLE faces `SHOT_449.4`, `SHOT_043.6`, `SHOT_630.0`, `SHOT_244.0`
5. `SHOT_719.0-724.4` (portal)
6. everything else

Because all 14 come from one file, the upload replaces them all at once. The priority order matters for QA, and for where a better master than the upload would still pay off (ranks 1–3).

## 1.3 What I need from you before Phase 2

1. **Confirm the upload as the replacement for `MEDIA_SRC`**: all 14 shots, applied with the +1 frame offset and an unchanged grade.
2. **Is a better master available?** A 4K or higher-bitrate original of the 48FILMZ footage would matter mainly for ranks 1–3, above all the full-frame hero. The 1080p upload is a large step on its own.
3. **Replacements for individual shots?** You may also have other footage to swap into specific shots, with different framing or duration. The manifest IDs above are the slots. For each one I'll check duration, framing, frame rate and aspect before applying anything, and report the adjustments.
4. **A vector logo (SVG/PDF)**, if you have one, would replace the traced JPEG.

Nothing has been replaced or re-rendered. Iteration 2C and the original final film are untouched.

## Files in this folder
- `manifest.md`: this document
- `manifest.csv`, `manifest.json`: machine-readable manifest; the JSON seeds the Phase 2 registry
- `quality_metrics.json`: per-shot detail and blockiness measurements
- `sheets/timeline_640_vs_1920.png`: where each shot is on screen and how much it is enlarged, now vs with the upload
- `sheets/crops_old_vs_new_1.jpg`, `_2.jpg`: the same region of each shot, current file ×3 vs upload
- `sheets/2C_softness_evidence_1to1.jpg`: 1:1 crops of the delivered 2C film at its softest moments
- `trace_footage.py`, `trace_visible.py`, `trace_mag.py`, `build_manifest.py`, `timeline_chart.py`, `quality_probe.py`, `summarise_trace.py`, `logs/`: reproducible audit
