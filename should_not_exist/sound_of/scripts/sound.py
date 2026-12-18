"""[SOUND OF] sound: the song (1:30.58-1:53.23) obeys the first caption; each caption gets its sound, first the
generic version; a short line-21 data chirp on every caption pop; the shatter arrives 2 s late; then digital silence."""
import numpy as np, sys
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx, film as F
SR = sx.SR; N = F.N; dur = N / sx.FPS; out = np.zeros((int(dur * SR), 2))
rng = np.random.default_rng(2)
def at(f): return int(f / sx.FPS * SR)
def put(x, f, g=1.0):
    a = at(f); b = min(len(out), a + len(x)); out[a:b] += (x[:b - a] if x.ndim == 2 else np.stack([x[:b - a]] * 2, 1)) * g
def bp(x, lo, hi): return signal.sosfilt(signal.butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(n, a=0.01, r=0.3): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
song = sx.song(F.T0, F.CUT - F.T0); put(song, 0, 0.9)
src = sx.src_audio()
def srcclip(sf, secs): a = int(sf / sx.FPS * SR); x = src[a:a + int(secs * SR)].mean(1); return signal.sosfilt(signal.butter(2, 150, 'high', fs=SR, output='sos'), x)
for b0, b1, cap, col, pic in F.SEG:      # line-21 chirp: clock run-in (7 cycles) + data bits, very short
    t = np.arange(int(0.09 * SR)) / SR; run = np.sin(2 * np.pi * 2000 * t) * (t < 7 / 2000)
    bits = np.sign(np.sin(2 * np.pi * 1000 * t)) * (rng.random(len(t)) > 0.5) * (t >= 7 / 2000) * 0.5
    put(bp(run + bits, 800, 6000) * 0.25, F.bf(b0))
put(srcclip(58, 2.3) * env(int(2.3 * SR), 0.02, 1.5), F.bf(4), 0.9)                    # [ENGINE REVS]
put(srcclip(140, 2.3) * env(int(2.3 * SR), 0.05, 1.5), F.bf(8), 0.9)                   # [TIRES SCREECHING]
n_ = int(2.3 * SR); spl = bp(rng.standard_normal(n_), 1500, 9000) * (0.6 + 0.4 * np.sin(np.arange(n_) / SR * 13) ** 2) * env(n_, 0.05, 1.2)
put(spl, F.bf(12), 0.5)                                                                # [WATER SPLASHING]
n_ = int(2.3 * SR); mur = sum(bp(rng.standard_normal(n_), f0, f0 * 1.4) * (0.5 + 0.5 * np.sin(np.arange(n_) / SR * rng.uniform(3, 7) + rng.uniform(0, 6))) for f0 in (300, 520, 800, 1200, 2100))
put(mur * env(n_, 0.2, 2.0), F.bf(20), 0.35)                                           # [INDISTINCT CHATTER]
n_ = int(4.5 * SR); rn = bp(rng.standard_normal(n_), 2500, 11000) * np.minimum(1, np.arange(n_) / SR / 0.5) * np.exp(-np.arange(n_) / SR / 4)
put(rn, F.bf(24), 0.35)                                                                # [RAIN]
n_ = int(1.4 * SR); sh = sum(bp(rng.standard_normal(n_), f0, f0 * 1.08) * env(n_, 0.001, rng.uniform(0.05, 0.4)) for f0 in rng.uniform(2500, 9000, 12))
sh += bp(rng.standard_normal(n_), 200, 3000) * env(n_, 0.001, 0.03) * 3
put(sh, F.bf(32) + sx.fr(2.0), 0.8)                                                    # glass shatters, 2 s late
out[at(sx.fr(F.CUT - F.T0)):] = 0                                                      # [NO AUDIO]: true digital silence
sx.write_wav('/home/user/video-editing/should_not_exist/sound_of/build/sound.wav', out); print('ok', len(out) / SR)
