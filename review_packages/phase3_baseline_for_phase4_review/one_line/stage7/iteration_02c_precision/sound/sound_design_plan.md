# Iteration 2C: sound design plan, timing map and mix status

**I cannot listen to audio.** The 2C mix (`one_line_2c_mix.wav`, muxed into the 2C film) is built, measured and timed to the 2C picture. It has **not been heard by me**. Treat it as a complete, technically verified draft that needs a human listening pass. I do not consider the sound design finished.

## 0. Status

**What is done:**

- The full mix is rebuilt procedurally by `film7/sound7.py` from the same sources as Stage 5:
  - the song window from M0, cut on LOCK;
  - footage engine beds;
  - synthesised accents;
  - the continuous "pen" line tone.
- The mix is re-timed to the 2C picture. The 2B mix was not: it still followed the Stage 5 clock, so it ignored the TIME RELIEF ramp and the new S7.
- New layers are designed and placed (sections 2–3).
- Objective checks pass (`sound_checks.md`):
  - −13.9 LUFS integrated (target −14);
  - −1.9 dBTP true peak (ceiling −2);
  - loudness range 5.1 LU;
  - no dead air.
- 25 of 48 designed events have a detectable onset within 25 ms; all six cuts, the release, the lock and the exit are within 9 ms.
- The other 23 events are deliberately soft or dense, or masked by the music. The staircase corner ticks are 25–35 ms apart: a ratchet, not separable hits.

**What needs a human ear:**

- the balance of the new S7 slice against the music;
- whether the time-relief underwater move reads as time slowing or as a mistake;
- the level of the room tone under the final hold;
- whether the corner ratchet is audible or should be dropped.

## 1. Clocks

The picture's world clock runs slower than the reel during TIME RELIEF, between 12.30 and 13.70 (`cine7.warp`):

- at reel 13.00 the world runs at 0.28×;
- around 13.2–13.4 it catches up at about 2×.

Every sound event inside that window is placed at the reel time where its picture event appears (`sound7.reel()`, the numerical inverse of `warp`), not at its world time. Outside the window, reel time equals world time. S7–S8 events use the delta clock `d = t − 18.315`.

## 2. Timing map (reel seconds; level is the fx-bus gain before loudness normalisation)

### THE FOLD (4.88–7.3)

| t | Event (picture) | Sound layers | Level |
|---|---|---|---|
| 4.884 | DROP: the page tips | sub impact 1.5 s, centred whoosh, Stage 5 accents | −4 / −9 |
| 5.34 / 5.41 / 5.48 | ONE goes back into its slot, E then N then O (the reverse of its entrance) | three small paper ticks, one per letter landing | −19 |
| 5.40 → 6.65 | the far end of the page bends up into a wall | `paper_fold`: a 1.25 s swell of 250–2200 Hz paper body, plus about 75 crackle grains (1.8–7 kHz), denser toward the crease, panned slightly right | −12 |
| 5.20 → 6.45 | the camera trucks laterally as the wall rises; the foreground (LINE., the cards) slides left to right past the far wall | a long, low whoosh panned −0.5 → +0.5, with the foreground | −19 |
| 6.42 → 6.97 | the dive on the beat (6.72) | centred whoosh peaking on 6.72 | −12 |
| 6.47 | the wall stands, the crease settles | latch tick plus a 0.9 s low thump (70 → 30 Hz) | −16 |
| 5.9–9.5 | figure cards stand and pass | latch + metal pings; doppler whooshes on their own side (Stage 5 layers kept) | −14 / −26 / −19 |

### TIME RELIEF (12.3–13.7)

| t | Event (picture) | Sound layers | Level |
|---|---|---|---|
| 12.50 | the line reaches the window's top | tick plus a 2637 Hz ping and a short riser into it | −10 / −18 / −20 |
| 12.55 → 12.74 | the seven slats step back into depth, one moment each | seven ticks, 30 ms apart, each with a ping falling a whole tone per slat (1760 Hz down): a descending figure for a descending staircase | −17 … −21 / −27 |
| 12.57 | time thickens (the slowdown begins) | 1.3 s sub swell (60 → 26 Hz) | −14 |
| 12.62 → 13.15 | while time is stretched | **the music goes under**: a 650 Hz low-pass window with 120 ms crossfades; the corridor engine bed stops at 12.55 | — |
| 12.94 → 13.31 | the line walks down the stairs: a right angle at every riser and tread | a tick at each corner the head turns, plus a 2349 Hz ping falling a semitone per corner: a quiet ratchet down the staircase | −18 / −29 |
| 13.20 → 13.70 | the catch-up: time snaps back, the whip into the type world | 0.5 s whoosh, −0.3 → +0.3 | −11 |
| 13.95 | the underline lands | tick (Stage 5) | −14 |

### S7 THE CUT (18.9–21.98): six cuts, phrased in pairs

| t | Cut | Picture | Sound layers | Level |
|---|---|---|---|---|
| 19.23 | 1 ARRIVAL, c = 1036 | the S6 line presses into the image and becomes a blade | `slice` (3.5–11 kHz burst, 18 ms decay, plus 0.9–3.2 kHz body, 45 ms), small crack, 1568 Hz ping | −8 / −18 / −24 |
| 19.33 | (lift) | the blade lifts off the surface | 140 ms air whoosh | −26 |
| 19.44 | (drop) | the blade falls toward cut 2 | 100 ms reverse impact ending on contact | −18 |
| 19.54 | 2 CEILING, y = 630 | everything above loses its charge | slice, crack, 1760 Hz | as cut 1 |
| 19.69 | 3 FLOOR, y = 1090 | everything below | slice, crack, 1976 Hz | as cut 1 |
| 19.99 | 4 LEFT, c = 554 | A's outer edge | slice panned with the cut's screen position, 2093 Hz | as cut 1 |
| 20.15 | 5 RIGHT, c = 1105 | D's outer edge | slice panned right, 2349 Hz | as cut 1 |
| 20.15 → 20.60 | **held breath** | the blade hovers; the remnant dims | nothing new: only the line tone of the blade's travel, then silence of the fx bus | — |
| 20.60 | 6 SPINE (release), c = 901 | the strike runs round all four outlines; everything else falls | louder slice, 0.3 s crack, 1175 Hz ping (1.4 s), **release sub** (80 → 30 Hz), two receding paper falls (L, R) | −5 / −11 / −16 / −7 / −16 −19 |
| 20.68 / 20.74 / 20.80 / 20.86 | pieces B, D, C, A separate in depth | shutter clack plus a short whoosh panned to the piece's side (A left … D right) | −15 / −21 |
| 20.70 | the camera orbits | 1.0 s whoosh, −0.6 → +0.7 | −15 |
| 21.22 / 21.34 / 21.46 / 21.58 | ink fills B, D, C, A (from the spine side) | tick plus a rising ping (1175 Hz × 1, 1.12, 1.24, 1.36) | −12 / −25 |
| 21.62 | the spine contracts onto the mark | short centred whoosh | −18 |
| 20.58 → 21.98 | into the lock | riser (1.4 s) and reverse impact (0.5 s) | −13 / −10 |

The **pen tone** (band-passed noise whose pitch and level follow the line's speed) is driven in S7 by the blade's own motion: anchor velocity, rotation and lift. It sounds only while the blade moves (lift, travel, drop) and is silent in each stillness. The stillnesses are audible as absences.

### S8 THE LOCK + ONE STROKE slate (21.98–25.00)

| t | Event | Sound layers | Level |
|---|---|---|---|
| 21.98 | LOCK: the music cuts; the line lifts the wordmark | sub impact (2.6 s), crack, 1760 Hz ping (2.6 s) | −2 / −12 / −16 |
| 22.03 → 25.00 | the stillness | faint paper room tone (120–1800 Hz), fading in over 0.6 s: the hold is quiet, never digitally silent | −26 |
| 22.53 → 23.23 | the hairline widens | the pen tone at 0.35 | — |
| 23.03 | ONE LINE. settles | tick | −18 |
| 23.95 → 24.80 | the line accelerates out of frame right | the pen tone rising (speed², up to 0.75), panning to +0.8 | — |
| 24.80 | the line leaves the frame | a tiny tick, off to the right | −17 |

## 3. Implementation requirements (for a human sound designer replacing the procedural layers)

1. **Picture lock first.** All times above come from code (`sound7.py` writes `one_line_2c_mix_events.json`). Re-run it after any picture change.
2. **The fold** needs a real large-paper bend:
   - a slow sheet flex, not a single crinkle;
   - foley of 90-gsm or heavier paper bent over about 1.2 s, with the crease settling on 6.47.
   - Do not use a whoosh for the fold itself: the whoosh is the camera.
3. **TIME RELIEF:**
   - The slowdown must be heard as time, not as an EQ mistake. Use the 650 Hz low-pass on the music (or a tape-stop-style pitch sag of about 3 semitones) only during 12.62–13.15, and release it into the catch-up whoosh.
   - The step ticks should be one recorded latch, pitch-shifted down a tone per slat.
4. **The cuts:**
   - Use one blade-through-paper recording (scalpel through heavy stock, close-miked), 120–150 ms, with the transient exactly on each contact frame.
   - Never time-stretch it: each cut gets the same sound, panned to the cut's position, so the six read as one tool used six times.
   - The spine gets a heavier take plus the sub.
   - Between cuts, leave the fx bus empty: the stillness is part of the cutting.
5. **Separation:** four short dry clacks (a print lifting off a table), in the order B, D, C, A, each panned to its piece.
6. **The lock:**
   - Keep the music cut hard on 21.978 (12 ms fade).
   - After it, only room tone, the ONE LINE. tick and the line's exit.
   - No sting, no logo whoosh: the restraint of the outro must also be in the sound.
7. **Delivery:**
   - −14 LUFS integrated, −2 dBTP ceiling, 48 kHz stereo, AAC 320k in the film;
   - the WAV is kept in `sound/`.
