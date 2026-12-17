# Phase 3: camera choreography, motion and visual refinement

**Phase 3 is closed.** The approved camera baseline is `renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4` (`BASELINE.md`, git tag `phase3-camera-baseline`). The final interpolation QC passed: `qc/INTERP_QC_REPORT.md`.

Start with `evaluation.md`, then watch `renders/COMPARE_P2_vs_P3_full.mp4`.

## Where the changes live
All the Phase 3 behaviour sits behind the `v7` switch `p3` (default `1`). To render the Phase 2 motion from the same code, set `S7V=p3=0`.

| File | What it does |
|---|---|
| `film7/cam8.py` | the Phase 3 tools: `soft` (tanh limit), `gsmooth`, `ArcRetime` (arc-length re-timing), `footage()` (playing within a take), `play_window`, `sharpen_hero`, `hero_frame` (interpolated slow motion) |
| `film7/paper.py` | the drop and fold keys, the chase bank, the floor figures |
| `film7/corridor.py` | the corridor bank, the wall footage |
| `film7/typeworld.py` | the whip re-time, the THROTTLE letters, the S6 FINAL hero |
| `film7/mark.py`, `film7/cut7.py` | the S7 hero time curve and pieces |
| `_lib/media.py retime` | the registry command for the new playing windows (history in `media/history/`) |

Switches: `S7V=sharp=0` turns off the hero sharpening; `S7V=smooth=0` turns off the hero interpolation.

## Scripts (`scripts/`)
| Script | Purpose |
|---|---|
| `cam_trace.py`, `cam_curves.py`, `charts.py`, `plot_audit.py` | camera curves |
| `flow_trace.py` | optical flow |
| `st_trace.py` | source-time trace (finds frozen footage) |
| `render_some.py` | renders chosen frames |
| `strip.py` | P2/P3 strips |
| `make_compare.sh` | comparison videos |
| `qa_p3.py` | QA |

## Re-rendering
Frames go to `frames/film_p3/` (not committed). Rendering takes about 20–30 s per frame per process, and 3–4 processes fit in memory. Encode settings: libx264 CRF 17, preset slow, yuv420p; audio stream-copied from the 2C mix.

## Closure QC scripts
`qc_smooth_trace.py` (interpolated reads per frame), `qc_decode_keys.py` (cache files), `qc_interp_audit.py`, `qc_blockiness.py`, `qc_tear_sheet.py`, `qc_ghost.py` (source level), `qc_film_crops.py`, `qc_temporal.py`, `qc_review_sheets.py` (film level). Outputs are in `qc/`.
