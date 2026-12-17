# Phase 3 closure — interpolation QC report (S6/S7 hero)

**Result: PASS.** No visible interpolation artifact in any of the 181 re-rendered frames (480–660) of the final film. **Rejected frames: none. Corrections: none.** The approved film was not changed.

I cannot watch video. This verdict rests on frame-by-frame inspection of stills (every frame at sheet size, every flagged case at 1:1) and on measurements, not on viewing in motion.

## What was audited
- **Which frames read interpolated footage** (`scripts/qc_smooth_trace.py` → `qc/smooth_trace_*.jsonl`): 171 film frames, 486–656.
  - Frames 480–485 and 657–660 read none.
  - Across those frames: 1,215 footage reads and 335 distinct source frames, of which 82 are original 24 fps frames and 253 are interpolated.
  - Source windows: S6 FINAL 488.0–490.6, and the S7 HERO 488.0–491.75 (its camera cut is at 491.88).
  - Cache files: `src_4ffbd6fbb7d8` / `src_3aa0fb5378c8` (96 fps), and `src_0cfec6dd823c` / `src_9825e76f17a9` (24 fps originals).
- **Source level, all 253 interpolated frames, against their bracketing originals:**
  - `qc_interp_audit.py`: block residual against an independent Farneback interpolation, plus the detail ratio.
  - `qc_blockiness.py`: a detector for motion-compensation block tearing on the 16 px grid.
  - `qc_ghost.py`: a test for cross-fade ghosting.
- **Film level:**
  - `qc_film_crops.py`: maps every flagged tile into the film frame that shows it (SIFT + RANSAC) and cuts 1:1 crops, final against v1 stepped.
  - `qc_temporal.py`: temporal consistency (flow-predicted residual) and sharpness pulsing, comparing P2, P3 v1 and P3 final.
  - `qc_review_sheets.py`: 12 sheets covering all 181 frames.

## Findings
| # | Finding | Where | On screen? | Action |
|---|---|---|---|---|
| 1 | **Real minterpolate block tearing** on the race number "6" and the helmet (`qc/suspect_top3_1to1.png`) | source frames 394, 398, 402 (and ghost-flagged 395–403): the last 0.1 s of the hero take | **No.** They are read only by film frames 650–655, where the hero is fully covered by the paper and logo. Those frames are pixel-identical (±2 levels) to the stepped render (`qc/film_vs_stepped_diff.json`). | none needed |
| 2 | **Mild block steps on the motion-blurred kerb stripes** in some interpolated frames (`qc/tear_rank_01-18.jpg`, `qc/tear_rank_19-36.jpg`) | scattered across both windows | **Not visible.** Many of the tiles fall outside the 9:16 crop of the 2.39:1 frame. Where they are on screen (S6 full frame at about 2.2×, inside the "O" at about 0.8×), the 1:1 film crops match the stepped render: the grade, grain and motion blur hide them (`qc/film_tear_crops_top18.jpg`). | none needed |
| 3 | **Ghost candidates 191 and 195** (film 546 and 548) | S6 | no: clean at 1:1, with no doubled contours (`qc/ghost_check_191_195.jpg`). The bike barely moves between those originals, so the score was metric noise. | none |
| 4 | **Doubled-looking contours at the S6→S7 seam** (568–575) | seam | **This is designed, not interpolation.** It is identical in P2, v1 and the final (`qc/seam_568_573_P2_v1_P3.jpg`): render motion blur plus the multi-stroke line. | none |
| 5 | **Interpolated source frames have about 24% lower Laplacian variance** than the originals (median ratio 0.76; mostly compression noise) | source | no sharpness pulsing on screen: interpolated-only film frames average 165 against 160 for frames that read an original; pulsing 0.070 (final) against 0.079 (v1) and 0.079 (P2) | none |

## Motion continuity (film, `qc/temporal_summary.json`, `audit/judder_final.txt`)
| Measure | P2 | P3 v1 (stepped) | **P3 final** |
|---|---|---|---|
| Judder, S6 hero 17.5–18.9 s | 0.43 | 0.41 | **0.28** |
| Judder, S7 hero 19.7–20.7 s | 0.49 | 0.41 | **0.36** |
| Temporal residual, 486–548 | 6.23 | 6.23 | **5.87** |
| Temporal residual, 549–635 | 5.00 | 5.35 | **4.11** |
| Max 99.5th-percentile residual, 549–635 | 71.7 | 77.4 | 77.3 |
| Sharpness pulsing, 549–635 | 0.079 | 0.079 | **0.070** |
| Frames where the final is >25% worse than both P2 and v1 | — | — | **none** |

- The hero source time rises strictly from frame to frame: S6 488.10 → 489.99 (frames 486–567) and S7 490.01 → 491.70 (frames 568–656). No repeats and no holds.
- The transitions (the "O" opening at 522–525, the S6→S7 seam at 568, the release to paper at 630–636) show no interpolation artifacts on the sheets.

## Deliverables
- `qc/review_480-495.jpg` … `qc/review_656-660.jpg`: all 181 frames, each labelled with frame, time, source type (O original / I interpolated) and on-screen difference from the stepped render
- `../sheets/P3_S6_S7_interp_QC_contact_sheet.jpg`: final QC contact sheet
- `qc/suspect_top3_1to1.png`, `qc/tear_rank_*.jpg`, `qc/film_tear_crops_top18.jpg`, `qc/ghost_check_191_195.jpg`, `qc/seam_568_573_P2_v1_P3.jpg`, `qc/film_flagged_overview.jpg`
- data: `qc/interp_audit.csv`, `qc/interp_audit_summary.json`, `qc/blockiness.json`, `qc/ghost.json`, `qc/temporal.json`, `qc/temporal_summary.json`, `qc/film_vs_stepped_diff.json`, `qc/closure_qa.json`
