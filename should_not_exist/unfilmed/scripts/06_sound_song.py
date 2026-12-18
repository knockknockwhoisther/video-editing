"""UNFILMED v3 sound: the user's song (1:20.0-1:41.0) lives inside the footage window. Heard from where the footage
camera is: level and brightness fall with our distance from it; inside the hole it is gone; when we merge with the
camera, the song's 1:39.6 downbeat lands exactly on the merge frame. Faint source recording underneath."""
import numpy as np, sys, importlib.util
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
s = importlib.util.spec_from_file_location('F', '04_film.py'); F = importlib.util.module_from_spec(s); s.loader.exec_module(F); U = F.U
MERGE_T = 470 / F.FPS; DOWNBEAT = float(sys.argv[1]); T0 = DOWNBEAT - MERGE_T
N = F.N; dur = N / F.FPS; x = sx.song(T0, dur + 0.05)[:int(dur * sx.SR)]
ns = len(x); fn = np.arange(ns) / sx.SR * F.FPS
dist = np.array([np.linalg.norm((-F.vcam(n)[0].T @ F.vcam(n)[1]) - (-U.cam_interp(F.footage_pos(n))[0].T @ U.cam_interp(F.footage_pos(n))[1])) for n in range(N + 1)])
g = 0.12 + 0.88 / (1 + (dist / 2.5) ** 2); fr = np.arange(N + 1)
m = (fr >= 440) & (fr < 470); g[m] *= np.linspace(1, 0, m.sum()) ** 2; g[(fr >= 462) & (fr < 470)] = 0; g[fr >= 470] = 1
ge = np.interp(fn, fr, g)[:, None]; be = np.interp(fn, fr, np.clip(g * 1.3, 0, 1))[:, None]
lp = signal.sosfiltfilt(signal.butter(4, 500, 'low', fs=sx.SR, output='sos'), x, axis=0)
out = (x * be + lp * (1 - be)) * ge
k = int((500 / F.FPS) * sx.SR); out[k:] *= np.linspace(1, 0, ns - k)[:, None]
sx.write_wav('/home/user/video-editing/should_not_exist/unfilmed/build/sound_song.wav', out)
print('song from', round(T0, 3), 'to', round(T0 + dur, 3))
