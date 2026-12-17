"""DIRECTION B - "THE DRAWING ROOM".
Precision as quiet. Close, dry, real materials (pen, paper, blade, chronograph, steel latch) and one felt-piano
motif that is completed only at the lock. Scale comes from SPACE (the room opening and closing), not from impacts.
No song, no sub, no whoosh. The machine is heard once, far away, at the word THROTTLE."""
import sys, numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from proof_lib import *

F0 = 119.4                                    # measured fundamental of the generated felt-piano note (el04)
A2, E3, B3, Cs4, A3, E4 = 110.0, 164.81, 246.94, 277.18, 220.0, 329.63
tl = Timeline(["foley", "pulse", "piano", "space", "far"])

paper = el("el01_paper_fold"); blade = el("el02_scalpel_card"); pen = el("el03_pen_line")
piano = el("el04_felt_piano_note", 0.10)      # trims the pre-roll before the hammer
latch = el("el05_steel_latch"); chrono = el("el06_chronograph_tick"); room = el("el10_studio_roomtone")
H_DESK = ir(0.35, 0.004, 7000, seed=11)       # editorial: a small dry room
H_HALL = ir(2.6, 0.022, 5200, seed=12)        # spatial: the page becomes a world
H_BRAND = ir(1.2, 0.010, 6000, seed=13)       # brand: warm, finished
tick_a = chrono[int(0.325 * SR): int(0.40 * SR)]; tick_b = chrono[int(0.575 * SR): int(0.65 * SR)]


def note(f, level=-24, dur=3.0):
    """one felt-piano note re-pitched from the generated sample; level = rms of its first 0.6 s"""
    x = resample(piano, f / F0)[: int(dur * SR)]
    return fade(x * (db(level) / max(np.sqrt((x[: int(0.6 * SR)] ** 2).mean()), 1e-9)), 0.001, 0.3)


def tick(k, level=-30, pitch=1.0):
    t = tick_a if k % 2 == 0 else tick_b
    return norm_rms(resample(t, pitch), level)


def wet(x, h, w, d=1.0):
    return reverb(x, h, wet=w, dry=d)


def stroke_bursts():
    """individual pen strokes found in el03 (energy peaks), returned as short clips"""
    m = mono(pen); e = np.convolve(m ** 2, np.ones(480) / 480, "same")
    from scipy.signal import find_peaks
    pk, _ = find_peaks(e, distance=int(0.12 * SR), height=e.max() * 0.15)
    return [pen[max(0, p - int(0.05 * SR)): p + int(0.09 * SR)] for p in pk]
STROKES = stroke_bursts()

# ==== PART 1 · 3.40-7.40 ============================================================================================
tl.place("space", fade(norm_rms(room, -50)[: int(4.3 * SR)], 0.3, 0.3), 3.1, 0, note="room tone (el10) under the page")
line = norm_rms(pen[int(1.3 * SR): int(2.75 * SR)], -28)
tl.place("foley", fade(wet(st(line, -0.25), H_DESK, 0.18), 0.12, 0.05), 3.0, 0, note="the pen draws the red line onto the bike (el03), close and dry")
for k, t in enumerate([b(6), b(7)]):
    tl.place("pulse", wet(st(tick(k, -29), 0.1), H_DESK, 0.15), t, 0, note="chronograph tick on the beat" if k == 0 else "")
# b(7)+ : the pen lifts and the clock stops. One beat of near-silence before the DROP.
# DROP: no impact. The first motif note, and the room opens from desk to hall.
tl.place("piano", wet(st(note(A2, -21, 4.0), 0), H_HALL, 0.55, 0.9), DROP, 0, note="DROP: motif note 1 (A2), the room opens into a 2.6 s hall")
air = filt(np.random.default_rng(3).standard_normal(int(2.6 * SR)).astype(np.float32), "bandpass", [180, 900])
tl.place("space", fade(wet(st(norm_rms(air, -44), 0), H_HALL, 0.9, 0.2), 0.25, 1.4), DROP, 0, note="the hall's air (very low): scale by space, not by level")
for i, t in enumerate(LETTERS):
    tl.place("foley", st(tick(i, -36, 1.6 + 0.12 * i), -0.2 + 0.2 * i), t, 0, note="ONE letters set into the slot: three tiny type-set clicks" if i == 0 else "")
fold = fade(paper[int(0.95 * SR):], 0.08, 0.0)   # rustle starts after the DROP
tl.place("foley", wet(pan_moving(norm_rms(fold, -27), -0.5, 0.45), H_HALL, 0.22), WALL - (2.36 - 0.95), 0,
         note="THE FOLD: real paper lift and fold (el01); its crease lands on the wall at 6.47")
tl.place("piano", wet(st(note(E3, -23, 3.0), 0.15), H_HALL, 0.5, 0.9), WALL + 0.01, 0, note="motif note 2 (E3) as the wall stands")
for k, t in enumerate(np.arange(6.72, 7.42, BEAT / 2)):
    tl.place("pulse", wet(st(tick(k, -31), 0.25), H_HALL, 0.2), float(t), 0, note="the clock returns at double time (8ths) into the chase" if k == 0 else "")

# ==== PART 2 · 12.00-14.40 ==========================================================================================
for k, t in enumerate(np.arange(11.75, TR0, BEAT / 2)):
    tl.place("pulse", wet(st(tick(k, -27), 0.2), H_HALL, 0.15), float(t), 0, note="8th-note clock through the corridor" if k == 0 else "")
fast = norm_rms(pen[int(2.9 * SR): int(3.6 * SR)], -27)
tl.place("foley", fade(wet(pan_moving(fast, -0.3, 0.3), H_HALL, 0.15), 0.1, 0.03), TR0 - 0.55, 0, note="the line races: fast pen")
# TIME RELIEF: everything stops at 12.30. Near-silence, then one note held in the hall.
tl.place("piano", wet(st(note(B3, -22, 3.0), 0), H_HALL, 0.75, 0.8), LINE_TOP, 0, note="TIME RELIEF: silence, then motif note 3 (B3) hangs in the hall")
for i, t in enumerate(SLATS):
    s = STROKES[i % len(STROKES)][: int(0.05 * SR)]
    tl.place("foley", st(norm_rms(resample(s, 1.5 * 2 ** (-i / 12)), -37), -0.45 + 0.15 * i), t, 0, note="slats: seven tiny paper flicks, falling" if i == 0 else "")
for i, t in enumerate(CORNERS):
    s = STROKES[(i + 3) % len(STROKES)]
    tl.place("foley", st(fade(norm_rms(s, -33 + i * 0.4), 0.002, 0.03), 0.3 * (-1) ** i), t - 0.03, 0, note="corners: the pen turns each corner, accelerating" if i == 0 else "")
for k, t in enumerate(np.arange(CATCH, TR1 + 0.01, BEAT / 4)):
    tl.place("pulse", st(tick(k, -31 + k * 0.5), 0.0), float(t), 0, note="catch-up: the clock restarts in 16ths" if k == 0 else "")
whip = STROKES[1]
tl.place("foley", st(fade(norm_rms(resample(whip, 1.25), -26), 0.002, 0.05), 0.5), TR1 - 0.02, 0, note="the whip: one fast pen flick")
# THROTTLE: black, anechoic. One dry tick, then - for the only time - the machine, far away through a wall.
tl.place("pulse", st(tick(0, -26), 0), THROTTLE, 0, note="THROTTLE: one dry tick, no room at all")
far = load(FOOTAGE, 720.9, 1.6)
far = filt(mono(far), "lowpass", 420); far = filt(far, "highpass", 70)
far = norm_rms(far, -36) * envelope(len(far), [(0, -30), (0.5, -6), (1.0, 0), (1.6, 0)])
tl.place("far", fade(wet(st(far, 0), H_HALL, 0.6, 0.5), 0.05, 0.3), THROTTLE + 0.05, 0, note="the engine, once, far away behind a wall (footage 720.9 s, LP 420 Hz)")

# ==== PART 3 · 19.10-23.90 ==========================================================================================
tl.place("space", fade(norm_rms(room, -52), 0.4, 0.4), 18.9, 0, note="room tone")
motif = [A2, E3, B3, Cs4, E4]
slice_ = blade[int(0.80 * SR): int(1.40 * SR)]                  # el02 transient sits at 0.93 s
for k, t in enumerate(CUTS[:5]):
    p = [-0.4, 0.4, 0.0, -0.25, 0.25][k]
    tl.place("foley", wet(st(norm_rms(slice_, -30), p), H_BRAND, 0.12), t - 0.13, 0, note=f"cut {k+1}: a real blade through card" if k == 0 else "")
    tl.place("piano", wet(st(note(motif[k], -26 + k * 0.6, 2.0), p * 0.6), H_BRAND, 0.35), t + 0.004, 0,
             note=f"cut {k+1}: motif note {['A2','E3','B3','C#4','E4'][k]} - each cut reveals the next note" if k == 0 else "")
full = blade[int(0.25 * SR): int(1.40 * SR)]
tl.place("foley", wet(st(norm_rms(full, -31), 0), H_BRAND, 0.15), CUTS[5] - 0.68, 0, note="SPINE: the full drawn slice; then the room is silent")
for t, name, p in PIECES:
    sl = paper[int(1.10 * SR): int(1.22 * SR)]
    tl.place("foley", st(fade(norm_rms(sl, -33), 0.003, 0.04), p), t, 0, note=f"piece {name}: card slides away")
inkn = [A3, Cs4, E4, 2 * B3]
for i, t in enumerate(INK):
    tl.place("piano", wet(st(note(inkn[i], -31, 1.6), [-0.3, 0.3, -0.1, 0.1][i]), H_BRAND, 0.4), t, 0,
             note="ink fills: four soft notes A3 C#4 E4 B4 - the last one unresolved" if i == 0 else "")
    tl.place("foley", st(fade(norm_rms(STROKES[i][: int(0.04 * SR)], -38), 0.002, 0.02), [-0.3, 0.3, -0.1, 0.1][i]), t - 0.01, 0)
# LOCK: the case closes. The motif resolves: A2-E3-A3-C#4 struck together, softly. No impact, no sub.
lat = latch[int(1.05 * SR): int(1.48 * SR)]                     # el05 transient at 1.15 s
tl.place("foley", wet(st(norm_rms(lat, -26), 0), H_BRAND, 0.15), LOCK - 0.10, 0, note="LOCK: a steel latch closes (el05)")
for f, lv in ((A2, -24), (E3, -27), (A3, -28), (Cs4, -30)):
    tl.place("piano", wet(st(note(f, lv, 4.0), 0), H_BRAND, 0.4), LOCK + 0.012, 0, note="LOCK: resolution chord A-E-A-C# (felt piano)" if f == A2 else "")
tl.place("pulse", wet(st(tick(1, -30), 0.0), H_BRAND, 0.2), SLATE_TICK, 0, note="slate: the last tick")

gains = dict(foley=0, pulse=0, piano=0, space=0, far=0)
pre = tl.mix(gains); trim = round(-3.0 - todb(np.abs(pre).max()), 2)
gains = {k: trim for k in gains}
rep = run_direction("DIRECTION_B", tl, gains,
                    notes=f"single mix-bus trim {trim} dB applied equally to all buses so the pre-master peaks at -3 dBFS; no bus normalised alone",
                    outdir=P4 + "direction_B")
print(json.dumps({k: rep[k] for k in ("premaster", "postmaster", "master", "sections_postmaster")}, indent=1))
