"""UNFILMED sound: only recorded sound exists. The source audio is read on the footage's own clock (it plays
backwards when the window travels backwards) and is heard from where the footage camera is: level and
brightness fall with our distance from it; behind the skyline it is almost gone; inside the hole: silence;
when we merge with the camera the full recording returns."""
import numpy as np, soundfile as sf, importlib.util
from scipy import signal
s = importlib.util.spec_from_file_location('F', '04_film.py'); F = importlib.util.module_from_spec(s); s.loader.exec_module(F); U = F.U
src, sr = sf.read('/home/user/video-editing/fpv_stress_test/cache/src_audio.wav')
N = F.N; T = N / F.FPS; ns = int(T * sr); t = np.arange(ns) / sr; fn = t * F.FPS
pos = np.array([F.footage_pos(n) for n in range(N + 1)], float)
src_t = np.interp(fn, np.arange(N + 1), pos) / F.FPS
L = np.stack([np.interp(src_t, np.arange(len(src)) / sr, src[:, c]) for c in range(2)], 1)
dist = []
for n in range(N + 1):
    R, tt = F.vcam(n); Rf, tf = U.cam_interp(F.footage_pos(n)); dist.append(np.linalg.norm((-R.T @ tt) - (-Rf.T @ tf)))
dist = np.array(dist)
g = 1 / (1 + (dist / 2.5) ** 2)
fr = np.arange(N + 1)
g[(fr >= 445) & (fr < 470)] *= np.linspace(1, 0, ((fr >= 445) & (fr < 470)).sum())   # the hole: silence
g[(fr >= 466) & (fr < 470)] = 0
g[fr >= 470] = 1
bright = np.clip(g * 1.4, 0, 1)
ge = np.interp(fn, fr, g)[:, None]; be = np.interp(fn, fr, bright)[:, None]
lp = signal.sosfiltfilt(signal.butter(4, 700, 'low', fs=sr, output='sos'), L, axis=0)
out = (L * be + lp * (1 - be)) * ge
# fade the very end with the title
out[int((500 / F.FPS) * sr):] *= np.linspace(1, 0, ns - int((500 / F.FPS) * sr))[:, None]
out = out / np.abs(out).max() * 0.89
sf.write('/home/user/video-editing/should_not_exist/unfilmed/build/sound.wav', out.astype(np.float32), sr, subtype='FLOAT')
print('ok', ns / sr, 'dist range', dist.min().round(2), dist.max().round(2))
