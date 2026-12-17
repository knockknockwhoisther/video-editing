# Phase 2 evaluation: footage replacement (2C + 1080p source)

## What this phase is, and is not
Phase 2 swaps the source media under Iteration 2C and builds the replace-footage architecture. Nothing creative changed: the camera, timing, animation, typography, compositing and sound are exactly 2C's. The film is therefore 2C with better pixels, not a new creative iteration. I score it on that basis. Camera choreography is Phase 3, sound is Phase 4 and creative refinement is Phase 5; none of them has started.

## Technical verification (`qa_p2.json`)
| Check | Result |
|---|---|
| Duration / frames | 25.000 s, 750 frames (counted by decoding) |
| Resolution / rate | 1080×1920, 30 fps, H.264 High, 79.1 MB |
| Audio | AAC 48 kHz stereo, 25.000 s; the 2C mix, unchanged; −14.0 LUFS integrated, LRA 5.1 LU, true peak −1.5 dBTP |
| Sync | same mix file and same frame timeline as 2C; picture timing unchanged (footage offset applied inside the decoder) |
| Black frames | none (blackdetect, 0.03 s minimum) |
| Frozen frames | none of 0.5 s or longer in the film (freezedetect). The frozen *footage* inside S7 is still there; see below |
| Missing / duplicated frames | none: 750 numbered frames, 657 re-rendered and 93 reused bit-exact from 2C |
| Unchanged regions | S8: 90 of 90 frames identical to 2C, as designed |
| Files untouched | original final film 47,052,349 bytes; the 2C film and all earlier iterations as they were |

## What changed on screen
Measurements per sequence, 2C vs Phase 2:
- **Change** is the mean absolute pixel change (0–255).
- **Detail** is the high-pass energy of the whole frame. It includes the film grain, which is identical in both, so it understates differences in the footage itself.

| Seq | Change | Share of pixels changed >8 levels | Detail 2C → P2 |
|---|---|---|---|
| S1 THE PAGE | 1.01 | 2.4% | 3.21 → 3.38 (+5%) |
| S2 THE FLOOR | 0.09 | 0.05% | +1% |
| S3 THE VISOR | 0.21 | 0.2% | +2% |
| S4 THE CORRIDOR | 0.91 | 2.3% | 1.26 → 1.31 (+4%) |
| S5 THE WORD | 0.26 | 0.6% | +2% |
| S6 THE COUNTER | 2.95 | 9.3% | 1.67 → 1.82 (+9%) |
| S7 THE MARK | 2.10 | 6.2% | 1.91 → 1.97 (+3%) |
| S8 THE LOCK | 0 | 0% | identical |

Seen at 1:1 (`sheets/P2_vs_2C_1to1_keyframes.jpg`, `renders/COMPARE_2C_vs_P2_detail_1to1.mp4`):
- **S6, counter → full frame (17.5–18.9 s): the one clearly visible gain.** The livery ("TYTLERS CYCLE RACING"), the gloves and the fairing edges go from smeared to sharp. It is the film's best footage moment and now holds up at full size.
- **S1 page photo and loupe:** cleaner fence, hay bales and rider, and less mush in the loupe. Modest at phone size, real on a large screen.
- **S4 exit window and TIME RELIEF:** a little crisper. Both shots carry motion blur in the source, and the render adds more, so the gain is limited.
- **THROTTLE letter faces:** slightly cleaner. They are on screen briefly and are mostly dark.
- **S7 CUT hero plate and separating pieces: no meaningful gain.** At 19.7 s and 21.3 s the softness comes from the render: S7's motion blur and the source frame frozen at 490.57 s, which is itself a motion-blurred frame. Resolution was not the limit here. The Phase 1 audit predicted that the hero would remain enlarged 2.3–3.3×; the crops show that the frozen, blurred frame matters even more.
- **Corridor walls and floor figures:** no visible change and no new aliasing in motion. The mipmaps work; I watched S2–S4 in the full comparison and saw no shimmer.

## Honest assessment
- **Source-footage quality:** improved, from about 6 to 7 out of 10. It is no longer the weak link in S1 and S6.
- **The film as a whole:** only slightly better. About 8.1 → 8.2 by my judgement, which is not your approval. The overall look, the camera and the weak stretches (the S7 separation, the fold hang, the even energy through 7–18 s) are exactly as they were. As a commercial it does not yet look substantially better, and the quality gate says so.
- **What the replacement did achieve:** it removed a ceiling. With source detail available, the camera and compositing work in Phases 3 and 5 can now hold footage close to the lens, where 2C had to avoid it.

## What Phase 2 exposed for the next phases
1. **S7 needs moving footage, not more resolution.** The hero shot freezes at reel 19.74 s, but the same camera shot continues in the source to 491.88 s, about 1.3 s more. Extending `mark.HERO` and reducing S7's own motion blur on the plate would make the new detail visible. This changes source timing, so it belongs to Phase 3 and needs your approval.
2. **Other frozen clips**, mainly `SHOT_449.4-450.0` (a 0.6 s window, held for most of its screen time) and the floor figure `SHOT_279.2-281.6`. The same fix applies: extend within the same shot.
3. **The 2.39:1 → 9:16 ceiling** on full-frame shots. Only a 4K master or a framing choice can lift it.
4. **Render time** rose to about 18 s per frame (2C was faster) because the full 1080p frames are graded even when footage is drawn small or off-screen. This could be optimised (grade at the size actually drawn) before Phase 3's many test renders.

## Deliverables
- `renders/ONE_LINE_P2_FOOTAGE_1080x1920.mp4`: the complete film
- `renders/COMPARE_2C_vs_P2_full.mp4`: full length, side by side
- `renders/COMPARE_2C_vs_P2_detail_1to1.mp4`: full length, centre crop at native pixels
- `sheets/P2_vs_2C_1to1_keyframes.jpg`, `sheets/P2_contact_sheet.jpg`, `sheets/matte_old_vs_new.png`, `sheets/test_pairs_1to1.jpg`
- `manifest_updated.md`: the manifest with replacement status
- `README.md`: the architecture and how to replace footage
- `qa_p2.json`, `qa_p2_frames.csv`
- Camera motion: unchanged from 2C, whose analysis is in `iteration_02c_precision/`.
- Sound: unchanged 2C mix. I have not listened to it, and I cannot.
