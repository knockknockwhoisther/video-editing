# Footage manifest: Phase 3 changes

The full manifest is still `../phase1_audit/manifest.md` plus `../phase2_footage/manifest_updated.md` (all 14 shots on MEDIA_SRC_1080). Phase 3 changes only the **playing window** of 10 shots. Each shot keeps its permanent ID. The registry (`one_line/media/registry.json`) records each new window as an alias in `window_index`, under `shots[ID].windows` and `shots[ID].take`, with a history entry (`media.py retime`). Code that still names the old window resolves unchanged.

Every new window ends inside the same continuous camera take. The take ends were checked by histogram cut detection and by eye on frame-by-frame filmstrips (`audit/takes/take_extensions.jpg`, `audit/takes/take_ends_fine.jpg`). Nothing crosses a camera cut, and no footage is stretched or duplicated.

| Shot ID | Old window | Phase 3 window | Take ends (camera cut) | Note |
|---|---|---|---|---|
| SHOT_043.6-048.4 | 43.6–48.4 | 43.6–50.2 | 50.35 | S4 walls, S5 letters |
| SHOT_112.0-116.8 | 112.0–116.8 | 112.0–117.3 | 117.46 | S5 letters (the exit window is unchanged) |
| SHOT_244.0-248.6 | 244.0–248.6 | 244.0–249.8 | 249.97 | figures, walls, letters |
| SHOT_279.2-281.6 | 279.2–281.6 | 279.2–281.75 | the whip pan blurs out after 281.8 | figure 1: plays slower (0.31×) to reach its end exactly as it leaves the screen |
| SHOT_449.4-450.0 | 449.4–450.0 | 449.4–452.6 | > 454 | was a 0.6 s window, the worst freeze; S7 piece C now plays |
| SHOT_488.0-490.6 | 488.0–490.6 | 488.0–491.75 | 491.92 | **the S7 hero**: 0.70× → 0.46× deceleration to the release instead of a 2.1 s freeze |
| SHOT_617.6-622.0 | 617.6–622.0 | 617.6–623.0 | continuous pull-out; stopped at 623 to keep the composition | |
| SHOT_630.0-636.0 | 630.0–636.0 | 630.0–639.9 | > 640 | |
| SHOT_649.6-650.6 | 649.6–650.6 | 649.6–651.3 | the shot darkens after 651.4 | S4 wall |
| SHOT_753.4-754.6 | 753.4–754.6 | 753.4–755.0 | the camera moves hard after 755.0 | |

Unchanged: 127.6–131.2, 664.8–672.0 (the page photograph, the clean plate and the bike matte track depend on its window), 666.0–674.0, 719.0–724.4.

Rule implemented in `film7/cam8.py footage()`. A usage keeps its Phase 2 rate when the take is long enough. Otherwise it decelerates, or runs uniformly slower, so the source reaches the take's end exactly when the usage leaves the screen.

Verification: `scripts/st_trace.py` records every footage read of the rendered film. Once a usage has started, no read repeats a source time (`audit/st_trace_p3_*.jsonl`). On the screen, the S7 hero's optical flow over 19.7–20.7 s rose from 2.8 to 5.5 px/frame (median): it moves.

Slow-motion read of the hero (S6 FINAL, S7 HERO): the same windows, read from a motion-interpolated 96 fps decode of the same take (`cam8.hero_frame`, ffmpeg minterpolate). No source outside the window is used. This removes the 24 → 30 fps judder.

Phase 3 closure QC: the interpolated reads cover film frames 486–656, from cache files `src_4ffbd6fbb7d8` (488.0–490.6 at 96 fps) and `src_3aa0fb5378c8` (488.0–491.75 at 96 fps). Their 24 fps originals are `src_0cfec6dd823c` and `src_9825e76f17a9`. No source outside the windows, no repeated source times, and no visible interpolation artifacts (`qc/INTERP_QC_REPORT.md`). The manifest is frozen with the camera baseline.
