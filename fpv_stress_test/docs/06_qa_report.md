# Technical QA report

Automated checks: `scripts/40_qa.py` → `docs/qa_report.json`. Visual checks: review sheets of the 1080p proof and the 4K delivery (every 2nd–4th frame), full-frame stills of every transition, and the final contact sheet (`renders/ZINDAGI_contact_sheet.jpg`).

**What I did not do:** I cannot watch video or hear audio. "Watch the complete final render" was done as frame-sequence inspection, not real-time viewing. Motion smoothness, the feel of the ramps, and the audible balance of the mix are unverified by perception. They are verified only by measurement. Please judge those yourself.

## Files
| File | Codec | Size | Frames | FPS | Video dur | Audio |
|---|---|---|---|---|---|---|
| `renders/master/ZINDAGI_master_3840x2160_prores422hq.mov` (local only, 3.96 GB, not in git) | ProRes 422 HQ 10-bit, 730 Mb/s | 3,962 MB | 1,041 | 24000/1001 | 43.418 s | PCM 24-bit 48 kHz, 43.406 s |
| `renders/ZINDAGI_4K_delivery.mp4` | H.264 High 3840×2160, 15.3 Mb/s | 82.8 MB | 1,041 | 24000/1001 | 43.418 s | AAC 320k, 43.413 s |
| `renders/ZINDAGI_1080p_delivery.mp4` | H.264 High 1920×1080, 8.9 Mb/s | 48.2 MB | 1,041 | 24000/1001 | 43.418 s | AAC 320k, 43.413 s |

## Picture
| Check | Result |
|---|---|
| Frame count / rate | 1,041 frames in all three files, constant 23.976 fps (matches the source; no rate conversion) |
| Accidental black frames (mean luma < 4 %) | **None.** The last 6 frames fade to ink by design. |
| Unintended duplicate frames (consecutive mean abs diff < 0.0015) | **None.** The count-in freezes are not exact holds: each carries a 2.5D push and live grain. |
| Hard cuts vs. music | Every edit cut lands exactly on a beat frame or a count/stab hit (offset 0–1 frame). The detector also flags high-motion frames inside the release burst (234–236), the whips (267–270, 782–796, 896–903), the spiral descent (419–442) and the end fade (1035–1038). Those are motion, not cuts. |
| Highlight clipping | 9 frames have >1 % pixels at 254–255: the garage sun flare (336–338) and the orange whip (787–795). Peak 3.7 % of the frame. These are source highlights pushed by halation. Accepted. |
| Shadow crush | Max 0.001 % of pixels at 0–1. Ink blacks sit at ~2 % by design. |
| Resolution | Final rendered from the 3840×2160 source frames (JPEG q2 cache of the AV1 decode) at full resolution. Proxies were used only for analysis and prototypes. |
| Transitions | Each transition was inspected as stills at full frame: ring wipe 407–422, white→white 597–619, duet page in/out, end card. The v1 white→white displacement artefact was found this way and replaced. |

## Audio
| Check | Result |
|---|---|
| Integrated loudness | −13.7 LUFS (target −14), LRA 3.0 LU |
| True peak | −1.0 dBTP; sample peak −0.95 dBFS; 0 clipped samples |
| Drop sync | Picture drop frame 231 = 9.635 s; mastered sub-bass onset 9.624 s → picture is 11 ms late (¼ frame). |
| Song end | Song cut on the 3:38.52 downbeat (+0.33 s, 0.22 s fade), with a convolution hall tail on that hit. Lands on the end-card cut (frame 991). |
| A/V length | Audio trimmed to picture length at mux (43.41 s vs 43.42 s). |

## Known weaknesses (honest list)
- Several source shots are heavily motion-blurred (chicane whip, rope-from-above, causeway road). They were used for energy, but on a 4K screen they read soft.
- The source is AV1 at 7 Mb/s for 4K. Fine detail is limited, and compression texture is visible in flat skies under close inspection. The grain partly masks it.
- The skyline matte is edge-based. A few pale, low-contrast distant towers are treated as sky, so the title passes in front of them rather than behind.
- The doughnut's tracked ellipse follows the hub well until the smoke engulfs the wheel (~src f198). It then fades out instead of holding.
- The mix balance (SFX 15–25 dB under the song) was set by measurement, not by ear.
