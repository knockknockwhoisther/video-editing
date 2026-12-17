# ONE LINE — Phase 2: replaceable source media ("Replace Footage")

## What changed
- The film no longer depends on a hard-coded video file. Every footage read in the code is a **shot**: a logical source window (a–z s) plus a time inside it, written `ol.frame(a, z, t)`. A **media registry**, `one_line/media/registry.json`, resolves each shot to the media file that backs it, with that file's time offset and pixel scale.
- All 14 shots from the Phase 1 manifest are registered. Each entry records:
  - a permanent ID (e.g. `SHOT_488.0-490.6`);
  - its logical window;
  - its media;
  - the code identifiers that use it (e.g. `mark.HERO`, `typeworld.FINAL`, `corridor.WALL_CLIPS[0]`);
  - every usage, with code site, description and on-screen reel times;
  - a replacement history.
- Two media are registered:
  - `MEDIA_SRC`: the original 640×268 file, kept as the backup and revert target;
  - `MEDIA_SRC_1080`: your 1920×804 upload, copied read-only to `source/footage/superbike_footage_1920x804.mp4`, with its sha256 recorded and an offset of +1/24 s measured at 8 points.
- **Applied:** all 14 shots → `MEDIA_SRC_1080`.

## How the replacement preserves the film
**Logical space.** Windows, source times and tracking data in the code are in the original file's time and pixel space (640×268, 24 fps). A media entry maps that space to its file: `file_time = logical_time + offset_s`, `file_px = logical_px × scale_to_logical`. Because of this:
- No trims or source times changed. The +1 frame offset is applied inside the decoder, so every clip shows the same instant it did.
- Camera moves, animation, masks, 3D geometry, image-plane positions, typography, transitions and effects are untouched. All framing in the code (`wl.cover_rect`) depends only on aspect ratio, which is identical (2.388:1). Images are mapped onto planes in design units, whatever their pixel size.
- The grade is unchanged. Both files are BT.709. The red-key blur in `ol.grade_red` now scales with frame width, so it covers the same logical area.

**Tracking and matte.** The S1 tracking data (`trk666_tyre*.json`) stays in logical 640 px; `exp_a.bike_rgba` scales it ×3 for the 1080p frames, which preserves the line exactly. The clean plate was rebuilt at 1920×804, as `graphics/plate_666_1920x804.png`, by a per-pixel median over 665.1–672.1 s. The original `plate_666.png` is kept. The matte's blur and morphology kernels scale with resolution, and small interior holes are filled on the high-resolution path. Old and new cut-outs agree with a mean IoU of 0.92 over 15 samples. The new one is slightly fuller at the rider's back; see `sheets/matte_old_vs_new.png`.

**Downscaled footage.** High-resolution footage drawn smaller than native (distant corridor walls, edge-on letters, floor figures) now gets mipmaps (`ol.PlaneImage.draw`), so it is filtered instead of aliasing.

**Everything is gated.** Without the registry (`OL_MEDIA_REGISTRY=off`, or any code other than `film7/run7.py`), the decoder, matte, grade and sampler follow exactly the old path for 640-wide images. Earlier iterations and the frozen 2B code render as they did.

## Verification
1. **Plumbing equivalence.** With the registry active and every shot still on `MEDIA_SRC`, frames 60, 390 and 590 are **bit-identical** to Iteration 2C's delivered frames.
2. **Affected-frame list.** I counted frames that read footage at all, even off-screen (the corridor lights take colour from the walls): 639 frames, all within 0–656. Frames 0–656 were re-rendered. Frames 657–749 (end of S7 and the S8 slate) contain no footage and were copied from 2C. Frames 405 and 700 rendered with the new media are bit-identical to 2C, which confirms the reuse is exact.
3. **Visual check.** 1:1 crops at seven moments, 2C vs Phase 2: same framing and timing everywhere, more detail where footage is large (`sheets/test_pairs_1to1.jpg`).

Full-film checks are in `evaluation.md`.

## How to replace footage (Premiere-style)
```
cd one_line
python3 _lib/media.py list                                        # shots and their media
python3 _lib/media.py register path/to/new.mp4 --id MEDIA_X       # probe, sha256, offset measured vs the original
python3 _lib/media.py check MEDIA_X --shot SHOT_488.0-490.6       # fps, aspect, coverage of the window (+0.5 s pads)
python3 _lib/media.py replace SHOT_488.0-490.6 --media MEDIA_X    # refuses if the check fails; history kept
python3 _lib/media.py affected SHOT_488.0-490.6                   # reel frames to re-render
python3 _lib/media.py revert SHOT_488.0-490.6                     # back to the previous media
```
- A replacement propagates automatically to every use of the shot (`mark.HERO`, `typeworld.FINAL`, the corridor wall, and so on), because they all read through the same window.
- `check` refuses a different frame rate or aspect ratio. Such footage needs an explicit fit decision, and nothing is ever stretched or silently cropped.
- A file that is not the same footage, i.e. a different take, needs its own offset; then use `register --offset S`.
- Every registry change is backed up in `one_line/media/history/`.

## Files changed (backups of the pre-Phase-2 versions in `one_line/media/history/`)
- `scripts/sb/core.py`: `_decode` and `Clip` accept a media tuple; the cache key includes the media.
- `concepts/_lib/cx.py`: `clip()` resolves media through the registry when one is active.
- `one_line/_lib/media.py` (new): the registry and its command-line tool.
- `one_line/_lib/ol.py`: mipmaps for footage wider than 640 drawn below native size; the red-key blur scales with width.
- `one_line/exp_a.py`: plate chosen by width; matte resolution-aware.
- `one_line/film7/run7.py`: activates the registry by default for film7.
