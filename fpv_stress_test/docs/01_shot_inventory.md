# Shot inventory — `Redbull f1 takes Miami - Johnny FPV.mp4`

Method: every one of the 1,297 frames was decoded (all-intra 960×540 proxy) and measured: luma, saturation, hue, HS-histogram distance to the previous frame (cut detector), Farneback optical flow (magnitude, median pan dx/dy, divergence = push/pull, curl = roll), and Laplacian sharpness. Data: `analysis/frame_metrics.csv`, `analysis/shots.json`. Visual review: `analysis/shot_strips_0..2.jpg` (6 frames per shot) and `analysis/full_sheet_0.5s.jpg` (every 12th frame). Hero frames were later inspected at full 3840×2160 from `cache/src4k/`.

Frame numbers are source frames at 23.976 fps. "Sub" = an in-camera transition inside a detected shot (the source edit is full of whip-blurs and dust/spray white-outs that the detector correctly does not call cuts).

| ID | Frames | Time (s) | Content | Camera / motion | Use | Notes |
|---|---|---|---|---|---|---|
| S00 | 0–49 | 0.00–2.09 | Causeway road, cruise ship, palms, car approaching far away | Low FPV forward push, then whip-dive into tarmac blur (f36–49) | B | Tarmac blur at f44–49 = natural whip transition; ship+palms = Miami establishing |
| S01 | 50–89 | 2.09–3.75 | Car slides out of a turn by cones; drone orbits in to a cockpit close-up (f70–80) | Orbit + near pass, strong roll (curl −2.5) | **A** | Best "partner" move: drone circles the car like a dance partner. f70–78 halo/cockpit close-up |
| S02 | 90–136 | 3.75–5.71 | Car through barrier chicane; whip-blur (f104–112) into high wide over curved kerbs | Chase, whip, roll | B+ | Curved red/white kerbs = graphic arcs |
| S03 | 137–175 | 5.71–7.30 | Rear-wheel doughnut, extreme close-up, smoke, #33, tyre marks | Slow lateral drift, very stable | **A** | Hero texture shot. Stable enough to freeze. Smoke = volumetric |
| S04 | 176–217 | 7.34–9.05 | Full side profile of car spinning a doughnut; smoke engulfs frame by f210 | Slow push | **A** | Pirouette. Tyre arcs on ground = choreography notation. Smoke white-out end |
| S05 | 218–231 | 9.09–9.63 | Hairpin, car approaches, drone dives onto it | Fast dive (div +3.3) | B | Short; good impact cut |
| S06 | 232–263 | 9.68–11.01 | Underpass car blur → dark parking deck with pillars | Dark, low luma 51 | B | Pillars = rhythm; dark = contrast/breath |
| S07 | 264–310 | 11.01–12.97 | Chase behind car in the garage, sunlit exit flare | Follow, slight roll | B+ | Flare at f300–310 is a natural light transition |
| S08 | 311–374 | 12.97–15.64 | Top-down spiral ramp (concentric rings, planter at centre) descending; car spirals down | Rotating descent (curl +4.7, strongest in film) | **A** | Pure geometry. Rhymes with the doughnut circle |
| S09 | 375–464 | 15.64–19.39 | High top-down parking lot, car on long straight; tilts up to stadium + cable cars | Tilt-up reveal | B | Graphic top-down at start (f375–400) |
| S10 | 465–523 | 19.39–21.85 | Low flight over marsh/lily water, sky reflections | Fast low push, roll | B+ | Water/sky reflection; greens are drab, needs grade |
| S11 | 524–573 | 21.86–23.94 | Wakeboarder (cable-towed) side profile, huge spray fan | Locked parallel tracking | **A** | Very stable — ideal for split-screen and isolation |
| S12a | 574–~617 | 23.94–25.7 | Wakeboarder from above with rope, clouds reflected | Orbit | B+ | |
| S12b | ~618–~700 | 25.7–29.2 | Wakeboarder side profile, spray, flash to camera | Tracking | **A** | |
| S12c | ~700–739 | 29.2–30.82 | Spray fills frame → white | Push into spray | A (transition) | Natural spray white-out |
| S13 | 740–772 | 30.86–32.20 | Car on white dirt road toward camera, dust | Push | B+ | Dust white-out at f763–772 |
| S14 | 773–829 | 32.24–34.58 | Out of dust: car drifting on dirt road, huge dust plume, canal | Pull-back and side track | **A** | Dust plume = rhyme with wakeboard spray |
| S15 | 830–945 | 34.62–39.41 | Stadium roof edge → dive into Hard Rock stadium bowl → car drives on American-football field | Dive + orbit | **A** | Field yard lines = a dance floor with marks |
| S16 | 946–1005 | 39.46–41.92 | Car through barriers, orange whip-blur (f957–975), high top-down chase | Whip, top-down | B+ | Orange whip = warm natural transition |
| S17 | 1006–1115 | 41.96–46.50 | White roof dive → top-down chase through circuit to close 3/4 car | Top-down tracking | **A** | Car small in big geometry; ends on close hero |
| S18a | 1116–~1145 | 46.55–47.7 | Low over causeway road, palms, sun | Push | B | |
| S18b | ~1150–1279 | 48.0–53.35 | Rise to aerial: MacArthur causeway, cruise ships, downtown skyline, bay | Slow rising pull, very stable | **A** | Ending shot; stable for planar tracking |
| S19 | 1280–1296 | 53.39–54.10 | Black | — | Reject | |

Weak / repetitive: S00 opening road (generic), S06 underpass blur (dark, muddy), S09 tilt-up (long and slow), S10 marsh (repetitive texture after 1 s), long portions of S12 (three takes of the same wake action), S16 barriers (repeats S02).

Natural transitions inside the source: tarmac whip (f44–49), barrier whip (f104–112), doughnut smoke white-out (f205–217), garage sun flare (f300–310), spray white-out (f700–739), dust white-out (f763–780), orange barrier whip (f957–975), white roof (f1006–1012), road whip (f1140–1150).

Visual rhymes found:
- Circle: doughnut tyre arcs (S04) ↔ spiral ramp rings (S08) ↔ drone orbit around the car (S01).
- White plume: wakeboard spray fan (S11/S12) ↔ F1 dust plume (S14) — the same shape from two "dancers".
- Floor marks: tyre marks (S03/S04) ↔ parking-lot lines (S09/S17) ↔ yard lines on the stadium field (S15).
- Long line: towing cable (S12a) ↔ causeway (S18b) ↔ white dirt road (S13).
