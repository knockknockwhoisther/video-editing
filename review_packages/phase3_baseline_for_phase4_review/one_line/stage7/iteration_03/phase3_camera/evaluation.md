# Phase 3 evaluation: camera choreography, motion and visual refinement

## Scope
Phase 3 works on the Phase 2 film: the camera, the motion and the footage timing. These did not change:
- the layout, typography, palette and copy;
- the sequence boundaries and the edit points;
- the sound, which is still the 2C mix, bit-identical (checked by decoding: maximum sample difference 0).

Phase 4 (sound) has not started.

I cannot watch video or hear sound. Everything below comes from measurements (camera curves, optical flow, frame differences, source-time traces) and from looking at still frames and strips. Only you can judge whether it *feels* better in motion.

## Technical verification (`qa_p3.json`; the previous version is `qa_p3_v1.json`)
| Check | Result |
|---|---|
| Duration / frames | 25.000 s, 750 frames (counted by decoding) |
| Resolution / rate | 1080×1920, 30 fps, H.264 High, 79.3 MB |
| Audio | AAC 48 kHz stereo, 25.000 s, the 2C mix, identical to Phase 2; −14.0 LUFS, LRA 5.1, true peak −1.5 dBFS |
| Black / frozen frames | none (blackdetect, freezedetect 0.5 s) |
| Missing / duplicate frames | none |
| Frozen *footage* | none: once a usage starts, no source time is read twice (`audit/st_trace_p3_*.jsonl`) |
| Untouched regions | S1: 146 of 147 frames identical to P2 (the fold starts on frame 146). S8: 90 of 90 identical |
| Earlier work | original final film 47,052,349 bytes, untouched. The P2 film and P3 v1 are kept |

## What changed, measured (details: `audit/camera_audit.md`)
| Moment | Phase 2 | Phase 3 |
|---|---|---|
| The drop 4.88 s | 18° image spin in two frames, sideways zigzag x 465 → 1557 → 302 | no spin; one tilt on the beat; in-image rotation peak 1.75 → 1.30°/frame |
| The fold 5.3–6.7 s | truck finished by 6.40, dead hold, then the dive | one truck that decelerates into the dive |
| Chase 7.0–9.2 s | roll steps of 572°/s, jitter, pinned at ±12° | smoothed bank, max 140°/s; in-image rotation 2.37 → 0.84°/frame |
| Corridor 9.8–12.8 s | bank −27…+36° (seasick weave) | −10…+11°, level enough to read the riders; rotation 2.07 → 0.97°/frame |
| The whip 13.05–13.9 s | two speed humps | one move; peak 16.4k → 9.9k u/s |
| S7 hero 19.7–21.9 s | one frame held for 2.1 s | plays on in its own take, easing from 0.70× to 0.46× |
| S6/S7 slow motion | 24 fps source stepped on the 30 fps timeline | motion-interpolated from its own take; judder S6 0.43 → 0.28, S7 0.49 → 0.36 (`audit/judder_final.txt`) |
| Ten floor, wall and letter clips | held on their last frame | play inside their verified takes; none crosses a camera cut |
| S6/S7 detail | soft | light unsharp mask at source resolution; detail 1.82 → 1.88 (S6) and 1.97 → 1.98 (S7) |

These were tried and rejected:
- a longer drop blend (it moved the impact 0.16 s off the beat);
- a stronger sharpen (it put halos on the number).

## Honest assessment
- **Motion quality:** clearly better on paper and in the strips. The worst flaws of Phase 2 were mechanical: the spin at the drop, the stepping bank, the corridor weave, the double whip and the frozen hero. All of them are gone, and nothing new broke in the QA.
- **The 7–18 s rhythm:** it is calmer around TIME RELIEF, so the whip and THROTTLE now read as releases. The middle is still dense, though. S5 was deliberately left alone, and the energy from 14 to 17 s is still fairly even. That is a creative question for Phase 5, not a camera bug.
- **Hero interpolation:** this is a trade-off. It removes judder. Interpolation can break up on fast edges, but I found no artifacts at 1:1 in the frames I inspected; I have not checked every frame.
- **Score:** my estimate is about **8.3–8.4**, up from about 8.2. That is still below the 8.5 bar, and it is not your approval. The film is smoother and more controlled, but the look and the structure are those of 2C. Phase 3 removes faults more than it adds new wow moments.
- **What would move it further:** the S5 energy plan, a decisive S7 separation (Phase 5), and the sound (Phase 4).

## Deliverables
- `renders/ONE_LINE_P3_CAMERA_1080x1920.mp4`: the complete film (final Phase 3)
- `renders/COMPARE_P2_vs_P3_full.mp4`: full length, P2 left, P3 right
- `renders/sequences/SEQ_01…05_*_P2_vs_P3_full_then_half_speed.mp4`: five sequences, each at full then half speed
- `sheets/P3_contact_sheet.jpg`, `sheets/strip_*.jpg` (P2 over P3), `audit/camera_curves_p2.png` and `audit/camera_curves_p3.png`
- `audit/camera_audit.md` (the updated camera and timing audit), `manifest_p3.md` (the updated manifest), `qa_p3.json` (QA)
- Kept for reference:
  - `renders/ONE_LINE_P3_CAMERA_v1_stepped_hero_1080x1920.mp4` and `renders/COMPARE_P2_vs_P3v1_full.mp4`: P3 before the hero interpolation
  - `renders/sequences/v1_stepped_hero/` and `sheets/v1_stepped_hero/`

## Phase 3 closure: final QC (added after approval in principle)
**Interpolation audit: PASS.** All 181 re-rendered frames (480–660) were inspected on review sheets, and every flagged case was checked at 1:1 against the stepped render and the source originals. The source-level checks covered block tearing, ghosting, residual against an independent flow interpolation, and detail. The film-level checks covered temporal consistency and sharpness pulsing.
- minterpolate *does* tear the race number and helmet in source frames 394–403. Those frames are read only at film frames 650–655, where the hero is fully covered, and the film there is pixel-identical (±2 levels) to the stepped render.
- Mild kerb block steps elsewhere are outside the 9:16 crop or hidden by the grade and grain.
- Rejected frames: none. Corrections: none. The film was not changed.

Final QA on the encoded film:
- 750 frames, 25.000 s, 1080×1920, 30 fps; no black, frozen, missing or duplicate frames;
- audio bit-identical to the 2C mix;
- S1 146 of 147 and S8 90 of 90 identical to P2;
- hero source time strictly increasing;
- encode against master frames: PSNR at least 37.6 dB (mean 40.6).

Phase 3 is **closed**. The approved camera baseline is `renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4`; see `BASELINE.md` and `qc/INTERP_QC_REPORT.md`. The self-score is unchanged at about 8.3–8.4, and it is not a creative approval of the film as a whole.
