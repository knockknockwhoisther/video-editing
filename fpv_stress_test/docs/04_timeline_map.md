# Timeline map (as built)

23.976 fps. Beat grid: drop at film 9.616 s, beat 0.56611 s. Bk = film frame of beat k after the drop (B0 = 231, B8 = 339 …). Source frame ranges are the actual re-timed ranges used (printed by `film_c.py` / `film_b.py`).

| Film frames | Film s | Music | Picture | Source | Speed | Technique |
|---|---|---|---|---|---|---|
| 0–26 | 0.00–1.10 | (pre-roll, song enters at 1.00) | Paper page; header writes in | — | — | Paper ground, type |
| 27–124 | 1.13–5.17 | 7 stabs, one beat apart | Notebook page: seven editorial windows open one per stab, each a live fragment (i pirouette, ii glissade, iii tour, iv pas de deux, v jeté, vi promenade, vii the stage) | S03, S11, S08, S01, S14, S15, S18b | 0.36–1.0 (per-window, fitted inside each shot) | Editorial layout, wipe reveals, frame-blended slow motion |
| 125–151 | 5.23 | count "5" | Freeze: doughnut. Hindi ५, tracked ellipse notation on the rear wheel | S04 f184 | freeze | Roto (GrabCut) + 2.5D parallax push |
| 152–177 | 6.34 | "6" | Freeze: rider and the F1 on the levee joined by a dotted line (A–B) | S11 f540 | freeze | Roto + 2.5D push |
| 178–204 | 7.42 | "7" | Freeze: spiral ramp, spiral notation ending on the car | S08 f330 | freeze | Rotating push, notation transformed with the image |
| 205–230 | 8.55 | "8" | Freeze: car head-on, forward path drawn | S01 f64 | freeze | Roto + 2.5D push |
| 231–257 | 9.62 | **DROP / "one"** | Release: the held car bursts into motion, drone orbit to cockpit | S01 64→89 | 2.2 → 0.62 | Radial zoom-blur burst, scale punch, speed ramp |
| 258–284 | | hook phrase 1 | Chicane, whip-blur | S02 90→131 | 1.0→2.6→0.9 | Ramp peaks inside the source whip |
| 285–297 | | | Hairpin dive | S05 218→231 | 1.0 | |
| 298–338 | | | Garage chase to sun-flare exit | S07 264→310 | 1.0→1.35 | |
| 339–365 | 14.14 | hook phrase 2 | Tyre smoke close-up | S03 141→160 | 0.7 | Optical-flow interpolation |
| 366–406 | | | Doughnut profile; tracked spinning ellipse + beat counts 1–3 | S04 176→214 | 1.0→0.85 | Template tracking, notation |
| 407–422 | 16.98 | | **Ring wipe**: smoke white-out opened ring by ring onto the spiral | S04 tail → S08 | | 5 annular clock sweeps, alternating, vermilion hairlines |
| 423–447 | | | Spiral descent into the garage | S08 311→373 | 1.6→1.4 | Motion-blur accumulation |
| 448–474 | 18.68 | hook phrase 3 | Low flight over marsh | S10 466→509 | 1.6 | |
| 475–528 | 19.81 | | **Duet page**: "pas de deux — duet for two wakes": जल water / धूल dust, panels wipe in from opposite sides, a dotted line joins the two plumes | S11 524→, S14 782→ | 0.85 / 0.80 | Editorial layout on paper |
| 529–555 | | | Rider from above with tow rope | S12a 586→613 | 1.0 | |
| 556–582 | 23.20 | hook phrase 4 | Rider side profile, spray fan | S12b 645→672 | 1.0 | |
| 583–596 | | | Push into the spray | S12b/c 676→705 | 1.3→3.0 | Accelerating ramp |
| 597–619 | | | **White → white**: spray white-out becomes dust white-out | S12c 722–739 → S13 760–775 | | Luma-keyed dissolve (v1 displacement rejected) |
| 620–664 | | | The car bursts out of the dust plume | S14 773→820 | 0.45→1.5→1.3 | Decelerate-into / accelerate-out ramp |
| 665–718 | 27.74 | groove phrase 1 | Stadium roof edge → dive into the bowl | S15 832→898 | 1.25 | |
| 719–772 | | | **The floor**: car on the field; "centre stage" ellipse and 8 count marks chalked on the turf, car path dotted | S15 914→945 | 0.57 | Ground-plane homography chain, KLT, notation in plane space |
| 773–800 | 32.26 | groove phrase 2 | Barriers, orange whip | S16 948→986 | 1.0→1.7→1.0 | |
| 801–854 | | | Top-down chase; ground-anchored dotted trail with numbered beat dots | S17 1026→1096 | 1.3 | Homography-anchored trail |
| 855–881 | | | Hero close, slow | S17 1097→1113 | 0.6 | Optical-flow interpolation |
| 882–908 | 36.79 | groove phrase 3 | Causeway road into whip | S18a 1118→1157 | 1.0→2.4 | |
| 909–990 | 37.91 | | **The stage**: rising aerial over the bay; ज़िंदगी rises from behind the skyline | S18b 1185→1259 | 0.95→0.85 | Edge-based sky matte per frame, skyline similarity track |
| 991–1040 | 41.33 | **music stops on the downbeat** (+ hall tail) | End card on paper; floor line draws; vermilion dot; fade to ink | — | — | |

Total: 1,041 frames = 43.42 s.
