"""FLYBACK sound: the song (1:56.4-2:21.55) plays through the television: small-speaker band-limit and soft
saturation, a tiny dip at the start of every field (vertical blanking), the power click and degauss thunk, static on
ignition, the 15,734 Hz line whine while the set is on, a magnet hum, and at switch-off the song dies with the picture."""
import numpy as np, sys
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx, film as F
SR = sx.SR; dur = F.N / sx.FPS; ns = int(dur * SR); out = np.zeros((ns, 2)); rng = np.random.default_rng(3)
def at(f): return int(f / sx.FPS * SR)
def put(x, f, g=1.0):
    a = at(f); b = min(ns, a + len(x)); out[a:b] += (x[:b - a] if x.ndim == 2 else np.stack([x[:b - a]] * 2, 1)) * g
def sos(kind, f, o=2): return signal.butter(o, f, kind, fs=SR, output='sos')
song = sx.song(F.T0, F.OFF_T - F.T0)
song = signal.sosfilt(sos('high', 160), song, axis=0); song = signal.sosfilt(sos('low', 7500), song, axis=0); song = np.tanh(song * 1.6) / 1.6
t = np.arange(len(song)) / SR; g = np.ones(len(song))
for s, d in F.FIELDS:                                   # vertical blanking: a 25 ms dip at every field start
    a = int(s / sx.FPS * SR); b = a + int(0.025 * SR)
    if a < len(g): g[a:min(b, len(g))] = 0.55
g = np.convolve(g, np.ones(200) / 200, 'same'); song = song * g[:, None]
on = np.minimum(1, np.arange(len(song)) / SR / 0.15)[:, None]; put(song * on, 0, 1.0)   # (TV is on from the start of the break)
put(signal.sosfilt(sos('band', [800, 6000]), rng.standard_normal(int(0.03 * SR))) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.004), F.F_ON, 0.8)   # click
n_ = int(1.2 * SR); tt = np.arange(n_) / SR; thunk = (np.sin(2 * np.pi * 60 * tt) + 0.5 * np.sign(np.sin(2 * np.pi * 120 * tt))) * np.exp(-tt / 0.35)
put(signal.sosfilt(sos('low', 900), thunk), F.F_ON + 2, 0.6)                                           # degauss
n_ = int(1.5 * SR); put(signal.sosfilt(sos('high', 2500), rng.standard_normal(n_)) * (rng.random(n_) < 0.03) * np.exp(-np.arange(n_) / SR / 0.5), F.F_IGN - 6, 0.5)   # static
a, b = at(F.F_ON), at(F.F_OFF); tt = np.arange(b - a) / SR; out[a:b] += np.stack([np.sin(2 * np.pi * 15734 * tt)] * 2, 1) * 0.012   # line whine
m0 = sx.fr(16.09) + F.F_IGN - F.F_IGN; n_ = int(2.5 * SR); tt = np.arange(n_) / SR
put(np.sin(2 * np.pi * 50 * tt) * np.sin(np.pi * tt / 2.5) * 0.6 + signal.sosfilt(sos('high', 3000), rng.standard_normal(n_)) * 0.05, F.F_IGN + sx.fr(16.09) - F.F_IGN + F.F_IGN - F.F_IGN, 0.35)
n_ = int(0.6 * SR); tt = np.arange(n_) / SR; zh = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-tt / 0.12) + 40) / SR) * np.exp(-tt / 0.25)
put(zh * 0.4, F.F_OFF); put(signal.sosfilt(sos('band', [800, 6000]), rng.standard_normal(int(0.03 * SR))) * np.exp(-np.arange(int(0.03 * SR)) / SR / 0.004), F.F_OFF, 0.8)
n_ = int(2.0 * SR); tt = np.arange(n_) / SR; put(np.sin(2 * np.pi * 15734 * tt) * 0.010 * np.exp(-tt / 0.6), F.F_OFF)   # whine decays after power-off
out[at(F.F_OFF):] *= 1.0; sx.write_wav('/home/user/video-editing/should_not_exist/flyback/build/sound.wav', out); print('ok')
