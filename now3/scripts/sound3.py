"""V3 sound: the song is placed in the structure of the picture.
- acoustic depth: the deeper the travel P (world level), the further away the song: less top, more room, a little quieter;
  the pull-back brings it home, dry and close on the 146.31 s downbeat;
- air: noise whose level and band follow the travel speed dP/dn (surging with the bass, rising on the way in, falling on
  the way out);
- the bass break: the picture freezes, the song does not;
- 1283-1335: the song is gone; only the air of the pull-back, slowing; 200 ms of nothing; downbeat;
- hard stop at 1440; title in silence."""
import numpy as np, sys
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
sys.path.insert(0, '/home/user/video-editing/now2/scripts'); sys.path.insert(0, '/home/user/video-editing/now3/scripts')
import film3
SR = sx.SR; FPS = sx.FPS; NF = 1480; ns = int(NF / FPS * SR); rng = np.random.default_rng(4)
def at(f): return int(round(f / FPS * SR))
song = sx.song(90.58, NF / FPS + 1)[:ns].copy()
P = film3.travel_table(); fr = np.arange(ns) / SR * FPS; Pa = np.interp(fr, np.arange(NF), P)
# acoustic depth, processed in blocks with crossfaded filter states (simple: blend dry with a far version by depth)
far = signal.sosfilt(signal.butter(2, 3200, 'low', fs=SR, output='sos'), song, axis=0)
ir_t = np.arange(int(1.6 * SR)) / SR; ir = signal.sosfilt(signal.butter(2, 4000, 'low', fs=SR, output='sos'), rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.45)); ir /= np.abs(ir).sum() ** 0.5 * 6
room = np.stack([signal.fftconvolve(song[:, c], ir)[:ns] for c in (0, 1)], 1)
d = np.clip(Pa / 5.0, 0, 1)[:, None]
out = song * (1 - 0.55 * d) + far * 0.45 * d + room * (0.10 + 0.35 * d)
out *= (10 ** (-2.5 * d / 20))
# air of travel
v = np.gradient(P); va = np.interp(fr, np.arange(NF), v)
noise = rng.standard_normal((ns, 2)); hop = 2048; air = np.zeros((ns, 2))
for i in range(0, ns - hop, hop):
    sp = abs(va[i]);
    if sp < 1e-4: continue
    fc = np.clip(300 + 9000 * sp * 40, 300, 9000) if va[i] > 0 else np.clip(300 + 5000 * sp * 20, 300, 6000)
    sos = signal.butter(2, [fc * 0.6, min(fc * 1.6, 20000)], 'band', fs=SR, output='sos')
    seg = signal.sosfilt(sos, noise[i:i + hop * 2], axis=0) * np.hanning(hop * 2)[:, None]
    air[i:i + hop * 2] += seg * min(1.0, sp * 60) * 0.10
out += air
# the song's break 1283-1335: silence except the air; the song returns on the downbeat
a, b = at(1283), at(1335) - int(0.2 * SR)
fade = np.ones(ns); fade[a:a + int(0.25 * SR)] = np.linspace(1, 0, int(0.25 * SR)); fade[a + int(0.25 * SR):at(1335)] = 0
song_part = out - air; out = song_part * fade[:, None] + air * np.where(np.arange(ns) < b, 1, 0)[:, None]
# hard stop
s = at(1440); out[s - int(0.004 * SR):s] *= np.linspace(1, 0, int(0.004 * SR))[:, None]
tail = np.stack([signal.fftconvolve(song[s - int(0.25 * SR):s, c], ir) for c in (0, 1)], 1) * 0.5
out[s:] = 0; out[s:s + len(tail) - int(0.25 * SR)] += tail[int(0.25 * SR):][:ns - s]
out = np.tanh(out * 1.05) / 1.05
sx.write_wav('/home/user/video-editing/now3/build/sound.wav', out); print('ok')
