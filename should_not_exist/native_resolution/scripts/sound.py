"""NATIVE RESOLUTION sound: the song 2:07.96-2:32.0 with its 2:23.45 bass break replaced by true digital silence
(the photograph). Under the rider: Super 8 projector clatter at 18 frames a second. Under the car: tape hiss and
camcorder motor. The flash: a capacitor whine and a pop. In the silence, only the faint rustle of a print."""
import numpy as np, sys
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx, film as F
SR = sx.SR; T0 = 127.96; ns = int(F.N / sx.FPS * SR); out = np.zeros((ns, 2)); rng = np.random.default_rng(8)
def at(f): return int(f / sx.FPS * SR)
song = sx.song(T0, F.N / sx.FPS); out += song[:ns] * 0.9
a, b = at(372), at(435); out[a:b] = 0                                # the photograph: silence
def sos(k, f, o=2): return signal.butter(o, f, k, fs=SR, output='sos')
def clatter(n_):
    x = np.zeros(n_); step = SR / 18
    for i in range(int(n_ / step)): k = int(i * step); x[k:k + 90] += rng.standard_normal(min(90, n_ - k)) * np.exp(-np.arange(min(90, n_ - k)) / 25)
    return signal.sosfilt(sos('band', [900, 5000]), x) + signal.sosfilt(sos('low', 300), rng.standard_normal(n_)) * 0.05
def lay(x, f0, f1, g):
    a_, b_ = at(f0), min(ns, at(f1)); seg = x[:b_ - a_]; e = np.minimum(1, np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (0.15 * SR))
    out[a_:b_] += np.stack([seg * e] * 2, 1) * g
for f0, f1 in ((0, 108), (217, 326), (435, F.N)): lay(clatter(at(f1) - at(f0)), f0, f1, 0.10)
hiss = signal.sosfilt(sos('high', 4000), rng.standard_normal(ns)) * 0.3 + np.sin(2 * np.pi * 120 * np.arange(ns) / SR) * 0.05
for f0, f1 in ((0, 108), (108, 217)): lay(hiss[at(f0):], f0, f1, 0.06)
n_ = int(0.45 * SR); tt = np.arange(n_) / SR; whine = np.sin(2 * np.pi * np.cumsum(2500 + 5500 * tt / 0.45) / SR) * (tt / 0.45) * 0.25
out[at(372) - n_:at(372)] += np.stack([whine] * 2, 1)
pop = signal.sosfilt(sos('band', [200, 6000]), rng.standard_normal(int(0.06 * SR))) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.01)
out[at(372):at(372) + len(pop)] += np.stack([pop] * 2, 1) * 0.6
r = signal.sosfilt(sos('band', [1500, 7000]), rng.standard_normal(b - a - int(0.1 * SR))) * 0.012 * (rng.random(b - a - int(0.1 * SR)) < 0.3)
out[a + int(0.1 * SR):b] += np.stack([r] * 2, 1)                     # the print being held
sx.write_wav('/home/user/video-editing/should_not_exist/native_resolution/build/sound.wav', out); print('ok')
