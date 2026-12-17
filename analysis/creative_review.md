# Stage 5: Creative review for "#6: FROM THE GRID"

**Status: waiting for your approval. The full 25 s film has NOT been assembled or rendered.**

## What exists now
| File | What it is |
|---|---|
| `analysis/creative_analysis.md` | Reference breakdown (measured at 50 fps), critique of the first edit, footage inventory, music analysis, design system |
| `analysis/edit_decision_list.md` | Shot-by-shot EDL for all 25 s: source times, technique, transition, graphics, grade, sound. Updated to match what the prototypes actually do |
| `prototypes/P1`–`P6_*.mp4` | Six rendered prototypes, 540×960, 30 fps, with the soundtrack. Each is a real window of the timeline, made by the same code that would make the final |
| `prototypes/contact_sheet.jpg` | 8 frames taken from each rendered prototype |
| `previews/soundtrack_v1.wav` | Full 25 s mix: music, engine audio from the footage, and designed SFX. −13.9 LUFS, −0.9 dBTP |
| `previews/stills_*.jpg` | Test frames from the development passes (A–C are before the fixes, D–E after) |
| `scripts/` | Whole pipeline: `sb/` (core, gfx, film, audio, render), `05_stills`, `06_audio_mix`, `07_prototypes`, `08_contact_sheet` |

## The six prototypes
| # | Window (reel s) | Focus | Techniques that are in the render |
|---|---|---|---|
| P1 | 1.000–3.663 | **Typography** | Type poster: FULL and THROTTLE in Anton, with the launch close-up visible only inside the letters. A full-width band between them shows the whole frame of the same launch. 2-frame negative on the drop. THROTTLE slides in along the logo's 62° axis with a red under-shard. Zoom-through the stem of the L into full-frame footage, with zoom blur. Frame-filling fly-by with extra directional blur |
| P2 | 8.547–13.431 | **Layered footage and compositing** | Rain triptych in three bands, each re-cut on its own timing (2 beats, 1 beat, off-beats), with 2-frame inverts in one band at a time. PRE / CI / SION, one syllable per band. Battle band with red echo trails, plus a time-echo stack (the same shot 0.25 s and 0.5 s late, in mono, above and below) and a tracking ring on #6. Hero freeze in a slanted shard window over red, a giant "6" behind it, background shards still moving. Release with zoom blur |
| P3 | 4.884–8.547 | **Graphic transitions** | Flame freeze with bloom. Tracked #6 close-up. Shard zig-zag: three 62° panels of one shot at different scales and time offsets, landing on beat, half-beat and beat, with red and white edge rules drawing on. Knee-down. Side fly-by with directional blur |
| P4 | 0.000–2.442 | **Monochrome and colour** | 6–10-frame mono strobe (grid, crew hands, red flag), with red kept only on the flag. A black void frame with a tiny "#6". Single-frame freeze on the exhaust flame with the orange kept. First full-colour frame on the drop |
| P5 | 13.431–18.315 | **Speed and motion blur** | Head-on #6 compressed about 3.5× and easing into real time. NO is keyed behind the rider; LIMITS slams in front. A burst of 5 fly-bys × 7 frames with motion-matched blur and one negative frame. In-camera whip with extended blur, draining to mono. Crash plays, then freezes in halftone with a ring and brackets, while the music drops under a low-pass for one beat. Knee-down slam-back with an invert |
| P6 | 19.536–25.000 | **Logo reveal and ending** | Closest #6 lean into a film burn. The four logo shards fly in along 62° carrying footage (#6, the battle, head-on, podium), then lock white one by one with metallic ticks. Glitch reveal: negative logo, then 2 frames of "GP" alone in outline in the wrong colour, then shards alone. Full logo slam with a red wordmark, tapes sliding in and drifting, a hard music stop and a sub impact ringing out to 25.0 s |

The six windows cover everything except 18.315–19.536 s (the podium band hold), which was checked only as stills.

## Problems found and fixed during prototyping
- The grid crops were dominated by a sponsor board → re-framed tighter, on the riders.
- The flame freeze missed the flame → re-centred on the flame.
- The FULL / THROTTLE panel floated with dead black above and below → rebuilt as a three-part poster: type, band, type.
- The shard speed lines were misplaced → replaced with edge rules that follow each panel's slanted edges. Panel order changed to centre, top, bottom, so the frame is never top-heavy.
- PRECISION in difference blend went muddy brown on the steel grade → now solid white.
- The echo background was too dark → replaced with the time-echo band stack.
- The **GrabCut cut-out of #6 failed**: the matte broke up on the low-resolution, compressed source → redesigned as a freeze in a shard window.
- The luma key ate LIMITS → LIMITS now sits in front, at the bottom.

## Honest limitations
1. **Resolution.** The footage is 640×268. Full-frame vertical shots are a crop of about 150 source pixels, upscaled more than 7× with FSRCNN. They read well only when there is motion blur. That is why the direction uses bands, type, triptychs and shards to show the whole frame wherever possible. A higher-resolution source would make the final noticeably sharper.
2. **Brand vs footage.** The footage is MotoAmerica / AMA superbike racing; AMA, Suzuki, Yamaha and Dunlop branding is visible in shot. The supplied logo is MotoGP. The edit pairs them as you asked, but published as is, the film would imply that this is MotoGP footage. Please confirm that this is intended, for example as a portfolio or spec piece.
3. **Ending.** From 20.76 to 22.59 s the logo shards are fairly small on a large black frame. If you want a bigger ending, I would scale the logo up (LOGO_W 900 → about 1000) and fill the black with a slow, very dark band of footage.
4. **THROTTLE** fills with mostly grey track, so it reads flatter than FULL. This can be fixed with a different crop or frame.

## Recommended direction
Approve **"#6: FROM THE GRID" as prototyped**: P4's mono tension → P1's type poster on the drop → P3's shards → P2's layering and hero freeze → P5's speed climax with the crash breath → P6's shard logo build and hard stop. Before the final render, apply the two refinements above (ending scale and THROTTLE fill).

**Final render, after approval:** 1080×1920, 30 fps, H.264 High at crf 16 / maxrate 20M, AAC 256k, exactly 25.000 s, to `final/superbike_reel_final.mp4`.
