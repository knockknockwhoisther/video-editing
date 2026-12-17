"""DIRECTION C - "THE SONG, RE-CUT".
The music leads and the music IS the sound design: the supplied song (licence unknown - TEMP ONLY) is not
decorated with effects; it is edited, slowed, gated, repeated and released by the picture. Almost no foley:
one paper fold, one latch. Every song edit lands back on the 98.3 BPM grid the picture was cut to."""
import sys, numpy as np
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from proof_lib import *
import librosa

tl = Timeline(["music", "foley"])
song = load(SONG, 0.0, 60.0)                                   # first 60 s; the reel uses song 6.862-31.862
S = lambda t: int(round((t + M0) * SR))                        # reel time -> song sample (2C mapping)
paper = el("el01_paper_fold"); latch = el("el05_steel_latch"); room = el("el10_studio_roomtone")
H_BRAND = ir(3.4, 0.02, 3800, seed=21)

# stripped versions of the song for THROTTLE: drums (percussive) + bass (harmonic below 160 Hz)
win = song[S(13.0): S(20.0)]
HP = [librosa.effects.hpss(win[:, c], margin=3.0) for c in range(2)]     # margin: the residual goes to neither
Hm = np.stack([h for h, _ in HP], 1).astype(np.float32)
Pc = np.stack([p_ for _, p_ in HP], 1).astype(np.float32)
strip = (Pc * db(3) + filt(Hm, "lowpass", 160, 4)).astype(np.float32)
STRIP0 = 13.0


def song_at(t0, t1):
    return song[S(t0): S(t1)].copy()


# ==== PART 1 · 3.40-7.40 ============================================================================================
# before the drop the song is heard 'through the page': mono, band-limited, distant
pre = song_at(3.0, b(7))
pre = filt(filt(pre, "highpass", 320), "lowpass", 2400)
pre = width(pre, 0.0) * db(-4)
# b(7): the song stops as if a hand stopped the platter (150 ms tape-stop), then one beat of silence
ts_len = int(0.15 * SR); rate = np.linspace(1, 0, ts_len) ** 1.3
stopx, _ = varispeed(song[S(b(7)): S(b(7)) + SR], rate)
stopx = filt(filt(stopx, "highpass", 320), "lowpass", 2400); stopx = width(stopx, 0.0) * db(-4) * np.linspace(1, 0.3, ts_len)[:, None]
tl.place("music", fade(np.concatenate([pre, stopx]), 0.3, 0.01), 3.0, 0,
         note="song intro through the page: mono, 320-2400 Hz, -7 dB; at b(7) a 150 ms tape-stop, then one beat of silence")
# DROP: the song returns full range and wide. No riser, no impact - the contrast is the drop.
d1 = song_at(DROP, 11.3)
tl.place("music", fade(width(d1, 1.12), 0.003, 0.05), DROP, 0, note="DROP: the song itself, full range, widened; nothing added")
fold = fade(paper[int(0.95 * SR):], 0.08, 0.0)   # rustle starts after the DROP
tl.place("foley", pan_moving(norm_rms(fold, -29), -0.5, 0.45), WALL - (2.36 - 0.95), 0, note="THE FOLD: the one foley of part 1 - a real paper fold, crease on the wall")

# ==== PART 2 · 12.00-14.40 ==========================================================================================
# TIME RELIEF as tape: the song slows to 0.30x (pitch falls ~21 semitones), is chopped by the slats and corners,
# then rushes back above normal speed and lands exactly in sync at 13.70 (the integral of the speed = 1.40 s).
n = int((TR1 - TR0) * SR); t = np.arange(n) / SR
r = np.ones(n)
RUSH = CORNERS[0]                                              # the tape starts to recover as the line turns its corners
a1 = t < 0.20; r[a1] = 1 - 0.70 * (t[a1] / 0.20)
hold = (t >= 0.20) & (t < RUSH - TR0); r[hold] = 0.30
u = (t[t >= RUSH - TR0] - (RUSH - TR0)) / (TR1 - RUSH)
base = 0.30 + 0.70 * u
need = (TR1 - TR0) - (r[t < RUSH - TR0].sum() / SR)
A = (need / (TR1 - RUSH) - 0.65) * np.pi / 2
r[t >= RUSH - TR0] = base + A * np.sin(np.pi * u)
def gate(n, floor, ramp=int(0.0015 * SR)):
    g = np.full(n, floor, np.float32); g[:ramp] = np.linspace(1, floor, ramp); g[-ramp:] = np.linspace(floor, 1, ramp)
    return g[:, None]


y, pos = varispeed(song[S(TR0):S(TR1) + SR], r * 1.0)
drift_ms = ((pos[-1] + 1 / SR) - (TR1 - TR0)) * 1000
for i, ts in enumerate(SLATS):                                 # the slats chop the slowed song: 7 x 12 ms gaps
    k = int((ts - TR0) * SR); y[k:k + int(0.012 * SR)] *= gate(int(0.012 * SR), 0.04)
for i, ts in enumerate(CORNERS):                               # each corner = a 9 ms gap: the line 'turns' the music
    k = int((ts - TR0) * SR); y[k:k + int(0.009 * SR)] *= gate(int(0.009 * SR), 0.08)
pre2 = song_at(11.6, TR0)
tl.place("music", fade(np.concatenate([pre2, y]), 0.05, 0.0), 11.6, 0,
         note=f"TIME RELIEF: tape slows to 0.30x, slats/corners gate it, rush to {r.max():.2f}x, lands in sync (drift {drift_ms:+.1f} ms)")
whip = song_at(TR1, THROTTLE)
tl.place("music", fade(whip, 0.0, 0.006), TR1, 0, note="whip: the song, back on the grid")
thr = strip[int((THROTTLE - STRIP0 + M0 - M0) * SR):]          # 'strip' already starts at reel 13.0
thr = strip[int((THROTTLE - STRIP0) * SR): int((14.9 - STRIP0) * SR)]
tl.place("music", fade(thr, 0.006, 0.2), THROTTLE, 0,
         note="THROTTLE: only drums + bass (HPSS); the lead line and any voice are removed - even energy, not busy")

# ==== PART 3 · 19.10-23.90 ==========================================================================================
tl.place("music", fade(song_at(18.8, CUTS[0]), 0.2, 0.004), 18.8, 0, note="song into S7")
frag = song[S(CUTS[0]): S(CUTS[0]) + SR]
for k in range(5):                                             # beat-repeat: every cut restarts the same fragment
    a, bb = CUTS[k], CUTS[k + 1]
    seg = frag[: int((bb - a) * SR)].copy()
    seg[: int(0.035 * SR)] *= 0                                # the cut itself is a 35 ms hole
    seg = fade(seg, 0.0, 0.004); seg[int(0.035 * SR): int(0.037 * SR)] *= np.linspace(0, 1, int(0.002 * SR))[:, None]
    tl.place("music", seg if k else fade(seg, 0, 0.004), a, -0.5 * k, note="S7: each cut = a 35 ms hole and the same phrase again (beat-repeat)" if k == 0 else "")
# the spine releases the loop: the song jumps forward to where it really is, and plays through the pieces and ink
rel = song_at(CUTS[5], LOCK)
tl.place("music", fade(width(rel, 1.15), 0.002, 0.008), CUTS[5], 0, note="SPINE: the loop releases into the real song position, wider")
# LOCK: the song ends on its downbeat (LOCK is beat 36) and that downbeat breathes out as a long low-passed tail
hit = song_at(LOCK, LOCK + 0.28) * np.linspace(1, 0, int(0.28 * SR))[:, None] ** 2
tail = reverb(filt(hit, "lowpass", 2600), H_BRAND, wet=1.0, dry=0.0)
tail = fade(tail * envelope(len(tail), [(0, -9), (0.3, -6), (4.0, -10)])[:, None], 0.03, 1.5)
tl.place("music", hit, LOCK, -1, note="LOCK: the song's own downbeat, cut short")
tl.place("music", tail, LOCK + 0.01, 0, note="... and its reverb tail (3.4 s) carries the resolution - the song breathes out")
lat = latch[int(1.05 * SR): int(1.48 * SR)]
tl.place("foley", st(norm_rms(lat, -30), 0), LOCK - 0.10, 0, note="LOCK: steel latch, quiet, under the downbeat")
tl.place("foley", fade(norm_rms(room, -52), 0.8, 0.4), LOCK + 0.1, 0, note="room")

gains = dict(music=0, foley=0)
pre_ = tl.mix(gains); trim = round(-3.0 - todb(np.abs(pre_).max()), 2)
gains = {k: trim for k in gains}
rep = run_direction("DIRECTION_C", tl, gains,
                    notes=f"single mix-bus trim {trim} dB on both buses; TEMP song (licence unknown) - internal proof only; TIME RELIEF tape drift {drift_ms:+.2f} ms",
                    outdir=P4 + "direction_C")
print(json.dumps({k: rep[k] for k in ("premaster", "postmaster", "master", "sections_postmaster", "notes")}, indent=1))
