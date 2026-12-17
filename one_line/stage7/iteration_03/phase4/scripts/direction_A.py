"""DIRECTION A - "THE MACHINE IS THE SCORE".
No song, no synthesiser. Every tone in the proof comes from engine recordings: the footage's own audio and one
generated close engine (el08), sustained granularly, re-pitched to a C-centred pentatonic, and played through
tuned resonators (the 'engine choir'). Silence is made by cutting the ignition."""
import sys, numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from proof_lib import *

C2 = 65.41; C3 = 130.81
ST = lambda s: 2 ** (s / 12)                     # semitone ratio
tl = Timeline(["engine", "choir", "pops", "after"])

# ---- material ------------------------------------------------------------------------------------------------
el08 = el("el08_engine_fullthrottle")              # fundamental measured 129.3 Hz (C3 -20 c): steady 1.05-2.40 s
TUNE08 = C3 / 129.3
far = load(FOOTAGE, 112.6, 2.2)                    # footage: steady distant engine, fundamental ~107.5 Hz
el09 = el("el09_engine_idle_cut")                   # idle 0.2-4.2 s, engine stops ~4.2 s
el07 = el("el07_exhaust_cooling")
room = el("el10_studio_roomtone")


def eng(dur, semis, seed, level=-20):
    """sustained full-throttle engine following a pitch curve in semitones above C3 (callable of output t)."""
    x = granular_sustain(el08, dur, lambda t: TUNE08 * ST(semis(t)), grain=0.09, seed=seed, region=(1.05, 2.40))
    return norm_rms(x, level)


def choir(x, notes, fb=0.994, damp=2600, level=-24, t60=None):
    """excite tuned combs with the engine itself: the engine 'sings' the chord."""
    return norm_rms(comb_bank(x, notes, fb=fb, damp_hz=damp, t60=t60), level)


def pop(seed=0, ratio=1.0):
    """one combustion: a 7 ms slice of the real engine with a fast decay."""
    rng = np.random.default_rng(seed); i = int(rng.uniform(1.2, 2.2) * SR)
    g = mono(el08[i:i + int(0.007 * SR)]).copy(); g *= np.exp(-np.arange(len(g)) / (0.0025 * SR))
    return resample(g, ratio)


# ==== PART 1 · 3.40-7.40 · opening tail, DROP, THE FOLD =============================================================
# the bike is far away under the editorial page: the footage's distant engine, retuned to C, narrow and dull
d = load(FOOTAGE, 112.6, 2.2)
d = resample(mono(d), C3 / 107.5)
d = filt(d, "lowpass", 1600); d = norm_rms(d, -22)
d = d[: int((b(7) - 2.9) * SR)] * envelope(int((b(7) - 2.9) * SR), [(0, -14), (0.9, -6), (b(7) - 2.9 - 0.02, 0)])
tl.place("engine", fade(st(d, -0.2), 0.3, 0.008), 2.9, -4, note="distant engine (footage 112.6 s) retuned A2->C3, LP 1.6 k, approaching")
tl.place("choir", fade(choir(d, [C2, C2 * 1.5], fb=0.996, level=-30), 0.4, 0.008), 2.9, -6, note="choir C2+G2 fed by the distant engine: a drone, barely there")
# b(7) = 4.27: IGNITION CUT. Total silence for one beat. Nothing anticipates the drop except its absence.
# DROP 4.884: the close engine arrives at full throttle, the choir opens to C-G-C-D
seg = el08[int(0.86 * SR): int(1.45 * SR)]                    # the real attack of el08 (throttle opening)
tl.place("engine", fade(resample(seg, TUNE08), 0.002, 0.08), DROP - 0.10, -5, note="el08 real throttle-opening attack, landing on DROP")
semis1 = lambda t: np.interp(t, [0, FOLD_UP - DROP, WALL - DROP - 0.01, WALL - DROP + 0.045, 2.6], [0, 0, 4, 2, 2])
e1 = eng(7.45 - DROP, semis1, seed=1, level=-17)
# the upshift at the wall: a 45 ms ignition cut (quickshifter)
cutA = int((WALL - DROP) * SR); e1[cutA:cutA + int(0.045 * SR)] *= 0.0
e1 = fade(e1, 0.03, 0.01)
e1st = pan_moving(e1, -0.15, 0.25)
tl.place("engine", e1st, DROP, 0, note="sustained engine: C (DROP) -> rises to E as the page folds up -> quickshift to D at the wall (6.47)")
tl.place("pops", st(pop(3), 0.1), WALL + 0.005, -14, note="the quickshift: one combustion pop inside the 45 ms cut")
tl.place("choir", fade(choir(e1, [C2, C3, C3 * 1.5, C3 * ST(14)], level=-25), 0.05, 0.3), DROP, -3, note="choir C2 C3 G3 D4 driven by the engine")

# ==== PART 2 · 12.00-14.40 · corridor tail, TIME RELIEF, whip, THROTTLE ==============================================
e2 = eng(TR0 + 0.06 - 11.6, lambda t: 7.0, seed=2, level=-18)                  # G, high rpm through the corridor
tl.place("engine", fade(st(e2, 0.0), 0.05, 0.06), 11.6, 0, note="engine at G (high rpm) through the corridor")
tl.place("choir", fade(choir(e2, [C2 * 1.5, C3 * 1.5, C3 * 2], level=-27), 0.1, 0.06), 11.6, -4)
# TIME RELIEF: the buzz decelerates into individual combustions (firing rate 196 Hz -> 9 Hz over 12.30-12.55)
tt = [TR0]; rate = 196.0
while tt[-1] < SLATS[0] - 0.02:
    k = (tt[-1] - TR0) / (SLATS[0] - TR0); rate = 196 * (9 / 196) ** k; tt.append(tt[-1] + 1 / rate)
train = grain_train(pop(5), [t - TR0 for t in tt], gains=list(np.linspace(1.0, 0.75, len(tt))))
tl.place("pops", train, TR0, -9, note="TIME RELIEF: engine decelerates into single firings (196 -> 9 /s)")
for i, t in enumerate(SLATS):                                                    # one firing per slat, falling
    tl.place("pops", st(pop(10 + i, ST(-i)), -0.3 + 0.1 * i), t, -11 - i * 0.6, note=f"slat {i}: one combustion" if i == 0 else "")
# the held tone: the choir keeps ringing on the frozen firing (fed by a single pop, long feedback)
imp = np.zeros(int(1.6 * SR), np.float32); imp[:len(pop(7))] = pop(7) * 6
tl.place("choir", fade(st(choir(imp, [C3 * 1.5, C3 * 2, C3 * ST(14)], t60=1.5, damp=1800, level=-22), 0), 0.005, 0.35), TR0 + 0.01, -2,
         note="suspension: G-C-D rung by one combustion, no other sound 12.74-12.94")
# the corners: firings return, one per corner, then accelerate back into the full engine at the catch-up
ct = list(CORNERS)
t = CORNERS[-1]; r = 1 / (CORNERS[-1] - CORNERS[-2])
while t < TR1:
    k = (t - CORNERS[-1]) / (TR1 - CORNERS[-1]); r = (1 / 0.03) * (196 * 0.03) ** k; t += 1 / r; ct.append(t)
train2 = grain_train(pop(9), [x - CORNERS[0] for x in ct], gains=list(np.linspace(0.7, 1.1, len(ct))), pans=list(np.linspace(-0.4, 0.3, len(ct))))
tl.place("pops", train2, CORNERS[0], -10, note="corners: one firing per corner, accelerating back to full rpm (catch-up 13.20 -> 13.70)")
whip = eng(THROTTLE + 0.02 - (TR1 - 0.15), lambda t: np.interp(t, [0, 0.15, 0.42], [7, 9, 3]), seed=4, level=-15)
tl.place("engine", fade(pan_moving(whip, 0.6, -0.7), 0.12, 0.012), TR1 - 0.15, 0, note="the whip: full engine returns and passes R->L with a doppler fall")
# THROTTLE: dark type world. Only the bike idling, close and dry: the throttle has not opened yet.
idle = norm_rms(mono(el09[int(0.25 * SR): int(1.5 * SR)]), -25)
tl.place("engine", fade(st(idle, 0.0), 0.02, 0.25), THROTTLE, 0, note="THROTTLE head: close idle (el09), nothing else")

# ==== PART 3 · 19.10-23.90 · S7 THE CUT, LOCK, slate ================================================================
steps = [7, 9, 12, 14, 16]                                                    # G A C D E: each cut moves the line up
def semis3(t):
    tt_ = t + 18.9
    k = sum(1 for c in CUTS[:5] if tt_ >= c)
    return steps[max(0, k - 1)] if k else 7
e3 = eng(CUTS[5] - 18.9, semis3, seed=6, level=-16)
for k, c in enumerate(CUTS[:5]):                                              # each cut = a 70 ms ignition cut
    i = int((c - 18.9) * SR); e3[i:i + int(0.07 * SR)] *= np.linspace(0, 1, int(0.07 * SR)) ** 4
e3 = fade(e3, 0.2, 0.004)
tl.place("engine", st(e3, 0.0), 18.9, 0, note="S7: engine on the limiter; each cut is an ignition cut, pitch steps G-A-C-D-E")
for k, c in enumerate(CUTS[:5]):
    tl.place("pops", st(pop(20 + k, 1.0 + 0.08 * k), [-0.5, 0.5, 0, -0.3, 0.3][k]), c + 0.004, -12, note=f"cut {k+1}: backfire pop" if k == 0 else "")
tl.place("choir", fade(choir(e3, [C2, C3, C3 * 1.5], level=-28), 0.3, 0.004), 18.9, -4)
# the spine: the engine is cut completely. One big combustion rings the choir.
imp = np.zeros(int(1.2 * SR), np.float32); pp = pop(30, 0.7); imp[:len(pp)] = pp * 9
tl.place("pops", st(pop(30, 0.7), 0), CUTS[5], -6, note="SPINE / RELEASE: total ignition cut, one deep combustion")
tl.place("choir", fade(st(choir(imp, [C2, C3, C3 * ST(16)], t60=1.1, damp=2200, level=-20), 0), 0.002, 0.4), CUTS[5], -2,
         note="the release rings C-C-E from that one combustion")
for t, name, p in PIECES:                                                     # the four pieces: four exhaust pops
    tl.place("pops", st(pop(40 + ord(name), 1.3), p), t, -15, note=f"piece {name}: exhaust pop, panned")
for i, t in enumerate(INK):                                                   # ink fills: single firings ring C E G D
    imp = np.zeros(int(0.8 * SR), np.float32); q = pop(50 + i); imp[:len(q)] = q * 4
    f = C3 * 2 * ST([0, 4, 7, 14][i])
    tl.place("choir", fade(st(choir(imp, [f], t60=0.9, damp=5000, level=-27), [-0.3, 0.3, -0.1, 0.1][i]), 0.002, 0.25), t, -3,
             note=f"ink fill {i+1}: one firing rings {['C4','E4','G4','D5'][i]}")
# LOCK: no hit. The ignition is switched off (el09's real stop) and one last firing rings the C chord: a cadence.
stop = el09[int(4.02 * SR): int(4.75 * SR)]
tl.place("after", fade(norm_rms(stop, -24), 0.004, 0.2), LOCK - 0.17, 0, note="LOCK: the real ignition-off of el09 (engine dies on the lock)")
imp = np.zeros(int(3.6 * SR), np.float32); q = pop(60, 0.8); imp[:len(q)] = q * 8
tl.place("choir", fade(st(choir(imp, [C2, C3, C3 * 1.5, C3 * 2, C3 * 2 * ST(4)], t60=3.2, damp=2400, level=-19), 0), 0.002, 0.6), LOCK, -6,
         note="LOCK cadence: C2 C3 G3 C4 E4 rung once by the engine, ringing ~3 s")
# after the race: the exhaust cools. Sparse, real, quiet. One tick lands on the slate.
cool = el07[int(1.1 * SR): int(4.4 * SR)]
tl.place("after", fade(norm_rms(cool, -36), 0.4, 0.5), LOCK + 0.55, 0, note="exhaust cooling ticks (el07), very low")
on = int(0.39 * SR); tick = el07[on - 200: on + int(0.12 * SR)]
tl.place("after", fade(norm_rms(tick, -27), 0.002, 0.05), SLATE_TICK, 0, note="slate: one cooling tick lands with the type")
tl.place("after", fade(norm_rms(room, -50), 0.8, 0.5), LOCK + 0.05, 0, note="room (el10), barely")

gains = dict(engine=0.0, choir=0.0, pops=0.0, after=0.0)
pre = tl.mix(gains); pk = todb(np.abs(pre).max())
trim = round(-3.0 - pk, 2)                                                    # one mix-bus trim so pre-master peaks at -3 dBFS
gains = {k: trim for k in gains}
rep = run_direction("DIRECTION_A", tl, gains,
                    notes=f"single mix-bus trim {trim} dB applied equally to all buses so the pre-master peaks at -3 dBFS (headroom); no bus normalised alone",
                    outdir=P4 + "direction_A")
print(json.dumps({k: rep[k] for k in ("premaster", "postmaster", "master", "sections_postmaster")}, indent=1))
