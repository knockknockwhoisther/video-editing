# Concept 04 — ONE TAKE

**Idea.** The whole commercial is one unbroken forward camera move, with zero cuts. Every shot is hidden
inside the previous one: a droste dive into the rider's helmet reveals the next shot. Footage hangs as panels
in a 3D corridor the camera flies through. Type is architecture you pass through (through the counter of
the A in FASTER). The logo is scattered at different depths and only assembles from the final camera
position (anamorphic). The edit itself is the idea: relentless, continuous momentum.

**Look.** Void black (#050505), acid chartreuse (#D7FF3A) used only for keylines, gates and flashes, and
white. Unbounded (wide, 800 weight) for gates and slogans, plus small tracked Unbounded labels as an
instrument readout (DEPTH, Z metres).

## Experiments (540×960 preview scale, 30 fps, −14 LUFS)
| file | what it tests |
|---|---|
| `C04_E1_droste_dive.mp4` (5.4 s) | A constant-rate exponential zoom through eight nested 9:16 frames (ratio 3.0). Each is covered so the next shot sits at the rider's helmet. One level per 2 beats before the drop, one per beat after. Acid keylines and a "NN / SRC" label on each nested frame. Ends on "NO CUTS." |
| `C04_E2_corridor_gate.mp4` (4.6 s) | A real pinhole-projected 3D corridor: footage panels on walls, ceiling and floor, perspective-warped with near-plane clipping and depth fog. The camera surges on every beat and steers into the counter of the A in a giant "FASTER" gate. Through it: an acid flash, and a new corridor of the fastest shots, all keylined. |
| `C04_E3_anamorphic_logo.mp4` (4.8 s) | Logo cut into 8 pieces (4 shards, wordmark in 4 slices), each placed at its own depth and back-projected so it aligns only from the end pose. The camera arrives on a curve. Pieces slide into register, lock on the music stop, acid flash and rules. |

## Files
- `build.py` — all three experiments.
- `graphics/` — stills sheets, soundtracks.
