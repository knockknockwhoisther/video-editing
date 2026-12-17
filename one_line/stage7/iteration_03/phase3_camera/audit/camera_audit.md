# ONE LINE — Phase 3A: camera and motion audit

**Base:** Phase 2 film `phase2_footage/renders/ONE_LINE_P2_FOOTAGE_1080x1920.mp4` (code frozen in `one_line/film7_p2/`).

## How the motion was measured

I cannot watch video, so the motion was measured two independent ways, both in motion rather than from stills:

1. **Camera curves** (`scripts/cam_curves.py` → `cam_curves_p2.json`, `cam_curves_p3.json`). Every sequence's own camera function is evaluated at 120 samples/s through the TIME RELIEF clock. Each sample records:
   - position, yaw, pitch, roll and focal length;
   - view-rotation speed, translation speed, zoom rate (d ln f/dt) and roll rate;
   - acceleration and jerk of a combined image-motion proxy.

   Charts: `camera_curves_p2.png`, `camera_curves_p3.png`.
2. **Optical flow of the rendered Phase 2 film** (`scripts/flow_trace.py` → `flow_p2.json`). This measures what the viewer actually sees move, 2D graphics included. For all 749 frame pairs it records:
   - Farneback flow;
   - median and p90 on-screen motion in px/frame at 1080 wide;
   - a fitted pan, zoom and rotation, plus the parallax residual;
   - frame difference, used to catch cuts and flashes.

In addition, `scripts/st_trace.py` records the source time that every footage read asked for, before any clamping. That is how the frozen-footage problems in 3C were located exactly.

Spikes at the world seams (9.77 portal, 12.82 corridor→type, 18.93 counter→mark) are coordinate-frame changes between worlds, not camera jumps. For those, the optical flow is the measure that counts.

## Per sequence (Phase 2 → Phase 3)

| Sequence | view rot. max / mean (deg/s) P2 → P3 | roll range (deg) P2 → P3 | roll rate max (deg/s) P2 → P3 | f range | flow median / p90 max (px/frame, P2) |
|---|---|---|---|---|---|
| S1 THE PAGE (0.00–4.88) | 1 / 0 → 1 / 0 | 0 → 0 | 0 → 0 | 2400–2660 | 1.5 / 153 |
| S2 THE FLOOR (4.88–7.33) | 396 / 55 → 381 / 54 | −12.0…12.0 → −3.7…7.8 | 142 → 64 | 800–2386 | 1.7 / 223 |
| S3 THE VISOR (7.33–9.77) | 123 / 23 → 123 / 23 | −12.0…12.0 → −8.0…8.4 | **572 → 140** | 955–1260 | 6.0 / 140 |
| S4 THE CORRIDOR (9.77–12.82) | 274 / 78 → 274 / 78 | **−27.4…36.3 → −10.1…10.7** | 174 → 64 | 420–1000 | 8.5 / 147 |
| S5 THE WORD (12.82–17.09) | (seam) / 74 → (seam) / 74; the whip peak is **310 → 242** | −14.0…4.0 | 41 → 29 | 820–1000 | 4.7 / 152 |
| S6 THE COUNTER (17.09–18.93) | 14 / 1 | −6.8…0 | 21 | 760–999 | 9.7 / 142 |
| S7 THE MARK (18.93–21.98) | 85 / 17 | −6.0…0 | 20 | 1000 | 2.7 / 57 |
| S8 THE LOCK (21.98–25.00) | 0 | 0 | 0 | 1000 | 0.1 / 0 |

## Each camera move: start/end, curves, motivation, problems

| # | Time (reel s) | Move | Curves / easing | Motivation | Verdict (P2) |
|---|---|---|---|---|---|
| 1 | 0.00–4.84 | S1: top-down long lens over the page, a slow settle (spring, distance 2640→2400) while the page is read | spring + ease_io; f 2400→2660→2400 | reading the page: restraint | **Good.** Correctly almost static. Most of the S1 on-screen motion is the line and the insets, not the camera. |
| 2 | 4.00–4.88 | the camera follows the falling line head down the page | head falls ∝ u² (gravity) | anticipation of the drop | **Good.** Accelerating (flow median 15→58 px/frame), as gravity should. |
| 3 | 4.84–5.40 | **THE DROP**: tilt from straight down to the horizon (pitch 90→15), f 2400→1050 | blend 0.30 s ease_io, then Pchip keys | the music drop | **Problem.** The look target slid sideways while the camera still looked straight down, an **18° image spin in two frames at 4.88–4.90** (yaw at pitch ≈ 90° is image rotation). The lateral position also went **out to x = 1557 and back** (465 → 1557 → 302): a zigzag on top of the tilt. Peak rotation 390°/s; flow p90 223 px/frame, the most violent moment of the film. |
| 4 | 5.25–6.72 | THE FOLD: lateral truck right-to-left while the page stands up behind | Pchip keys 5.25 / 5.80 / 6.40 / 6.72 | reveal of the world, parallax of the cards | **Problem.** Front-loaded: the whole truck was done by 6.40, then a dead hold to 6.72. It read as mechanical: move, stop, then the dive. |
| 5 | 6.72–7.30 | the dive into the chase on the beat | Pchip into cam_chase | the beat | **OK.** Strong and motivated. |
| 6 | 7.00–9.20 | S2–S3 chase along the line | x follows the line; **roll = clip(−0.004·ẍ, ±12)** | speed, the line leads | **Problem.** The bank was a clipped raw second derivative of a polyline: roll **steps of 5° per 1/120 s at 7.55–7.59** (572°/s), **jitter 7.98–8.45**, and long stretches pinned at exactly ±12°, which looked robotic. |
| 7 | 8.25–9.77 | crane down to the visor, push through the visor into black | seg ease_io; f ease_expo_in | the visor dive | **OK.** Physical (expo-in) and it ends in black. Kept. |
| 8 | 9.77–12.82 | S4 corridor: travel down the corridor, bank into its bends, settle on the exit window | Pchip arc length; **roll = 0.6·Δheading** | speed through the bends | **Problem.** The bank swung **−27° … +36°** at up to 174°/s: a weave that was over-complicated and seasick. The image-wide rotation is what makes 10–12 s feel uniformly busy. |
| 9 | 12.30–13.10 | TIME RELIEF: the clock slows to 0.28×, a sideways glide past the staircase | cosine bumps | the staircase separates in parallax | **Good.** Kept unchanged. |
| 10 | 13.10–13.90 | **THE WHIP** out of TIME RELIEF into the type world | Pchip keys **plus** the 2× catch-up clock | release after the slowdown | **Problem.** Two speed humps (13.26 and 13.44; speed 11k → 13k → 16k with a dip): a zigzag. Pchip flattens at the 13.10 key while the catch-up clock runs at 1.8×, so the release stuttered instead of being one decisive move. |
| 11 | 13.90–17.70 | S5: moves around THROTTLE, letters stand up | Pchip, 5 keys, roll −14 → +4 → −11 | around and through the letters | **Acceptable.** Hills of 150–200°/s, evenly spaced: part of the "uniform medium energy". Left alone (restraint). The whip fix and the corridor fix lower the energy on either side, so S5 now reads as a release, not more of the same. |
| 12 | 17.09–18.93 | S6: push into the counter, the race footage fills the frame | Pchip | the transition into S7 | **OK.** |
| 13 | 18.93–21.98 | S7 CUT: nearly static, a slow lean in (cut flurry), a high-left view of the release, back to the lock view | Pchip keys | watch the cuts | **Camera OK.** Footage problem: **the hero froze on 490.57 s from reel 19.74 to 21.9** (2.1 s held) and is soft (about 2.4× source magnification). |
| 14 | 21.98–25.00 | S8: locked; restrained one-stroke outro | none | settle, the logo | **Good.** Restraint is correct. |

## Rhythm 7–18 s (flow, P2)

On-screen motion median per half second sat between 3 and 23 px/frame, and the p90 peaks between 50 and 150, almost everywhere from 7 to 18 s. There was no clear anticipation (quiet) before the peaks. The two largest contributors were the corridor bank (8) and the whip (10). The Phase 3 changes remove the bank weave and turn the whip into one move. The progression becomes:

- chase (energy);
- visor dive (acceleration into black);
- corridor (fast but level, the speed reads as travel, not rotation);
- TIME RELIEF (held breath);
- the whip (one release);
- THROTTLE (orbit);
- counter push;
- S7 (near-static, the cuts carry it).

## Frozen footage (3C)

These were found with `st_trace.py`: every frame that asked for a source time past its window and was held on the last frame.

- the S7 hero (488.0–490.6) froze 19.74–21.87;
- the S7 piece C (449.4–450.0, a 0.6 s window!) was held for 20 frames;
- the S1–S3 floor figures 279.2, 449.4, 617.6 and 753.4 were held at their window ends;
- the S4 walls 449.4, 649.6 and 753.4;
- the S5 letters 43.6, 112, 244, 449.4, 617.6, 630 and 753.4.

The Phase 3 fix is in `film7/cam8.py` (`footage`, `play_window`, `hero_st`), with the registry `retime` command. Fill-in strips that check every take for cuts are in `audit/takes/`.

## Exact Phase 3 changes (all behind `v7` key `p3`, default `1`; `S7V=p3=0` renders the Phase 2 motion)

| Time | Change | Measured effect |
|---|---|---|
| 4.84–5.30 | the fold keys: pos and target leave the page together, peak x 1557 → 900 | no image spin; translation peak 11.0k → 8.5k u/s; the tilt itself stays on the drop beat (rotation peak 390 → 381°/s, kept as the film's designated impact) |
| 5.30–6.72 | one right-to-left truck 900 → 318 that decelerates all the way into the dive (2C stopped at 6.40) | no dead hold before the dive |
| 7.0–9.2 | the chase bank: Gaussian-smoothed (σ 0.26 s) lateral acceleration, soft tanh limit 9° | roll rate max 572 → 140°/s; no steps, no jitter, never pinned |
| 9.8–12.8 | the corridor bank: smoothed heading change, gain 0.42, soft limit 11° | roll range −27…+36 → −10…+11°; roll rate 174 → 64°/s |
| 13.05–13.90 | the whip re-timed by arc length on the reel clock (cubic Hermite, matching the start speed and the end velocity) | one hump: peak speed 16.4k → 9.9k, rotation peak 310 → 242°/s; the staircase glide before 13.05 unchanged |
| 18.93–21.87 | the S7 hero plays on in its take (window 488.0–491.75, camera cut at 491.88), decelerating 0.70× → 0.46× | no held frames (was 2.1 s) |
| S1–S7 | 10 shots play inside their verified takes; where a take is too short, the playback eases into slow motion instead of freezing | no held source frames once a usage has started (st_trace p3) |
| S6–S7 | the full-frame hero gets an unsharp mask at source resolution (amount 0.6, σ 1.4) | the number and lettering are crisper at 1:1 (`tests/sharp_cmp.jpg`) |
| S6–S7 | the full-frame slow-motion hero is read from a motion-interpolated 96 fps decode of its own take (`cam8.hero_frame`, ffmpeg minterpolate mci/aobmc) instead of nearest 24 fps frames | judder (std/mean of frame-to-frame change, whole hero windows, P2 → P3 v1 → final): S6 0.43 → 0.41 → **0.28**, S7 0.49 → 0.41 → **0.36** (`audit/judder_final.txt`); detail unchanged (Laplacian variance 136.1 → 135.9); no interpolation artifacts at 1:1 (`tests/smooth_vs_stepped_crop.jpg`) |

Tried and rejected: a longer page→horizon blend at the drop (0.42 s). It lowered nothing, because the tilt peak comes from the keys, and it moved the peak 0.16 s off the drop beat.

## Phase 3 closure: interpolation QC
The interpolated hero passed the final QC (`qc/INTERP_QC_REPORT.md`) with no corrections.
- Judder and temporal consistency on the final film, P2 → v1 → final: S6 judder 0.43 → 0.41 → 0.28; S7 judder 0.49 → 0.41 → 0.36; S7 temporal residual 5.00 → 5.35 → 4.11; no frame spikes.
- Hero source time rises strictly frame to frame: 488.10 → 489.99 (S6) and 490.01 → 491.70 (S7).
- The known minterpolate tears at source 394–403 are read only at film frames 650–655, under the paper and logo, so they are invisible.
- The camera choreography is frozen at this state (baseline: `BASELINE.md`).
