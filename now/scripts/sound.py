"""NOW IS A SURFACE: sound. The song (1:30.58 onward) is the film's clock. Each analogue section treats the song
with the same medium the picture is going through, so the sound is shaped by the same surface as the image:
  678-732 tape     wow & flutter (a time-varying delay line), dropouts and HF loss on every tear, head-switch buzz
  732-787 CRT      small-speaker band-limit, soft clip, the 15,734 Hz line whine
  787-841 film     optical-track band-limit, 18 fps shutter/claw clatter, hiss, flutter
  841-896 print    bit-crushed song, a copier lamp sweep on every kick, swelling as the ink floods
  470-656 block    a sub drone and a low-pass: we are outside the image, looking at time from the side
  1266-1331        the shelf sweep: the song ducks under a rewind scrub (the past played backward, fast)
  1331-1343        the film's first frame returns, with the song's first half-second: memory
  1343             hard stop, tail; silence under the title."""
import numpy as np, sys, json
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
SR = sx.SR; FPS = sx.FPS; NF = 1380; T0 = 90.58
ns = int(NF / FPS * SR); rng = np.random.default_rng(5)
M = json.load(open('/home/user/video-editing/now/analysis/music.json')); kicks = [k for k in M['kicks']]
def at(f): return int(round(f / FPS * SR))
def sos(kind, f, o=2): return signal.butter(o, f, kind, fs=SR, output='sos')
def filt(x, kind, f, o=2): return signal.sosfilt(sos(kind, f, o), x, axis=0)
def fade(n, a, b):   # raised-cosine 0->1 over samples
    w = np.ones(n); w[:a] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a)); return w
song = sx.song(T0, NF / FPS + 1.0)[:ns + SR]
out = song[:ns].copy()
def seg(f0, f1, proc, xf=0.02):
    """replace [f0,f1) of out with proc(song segment), crossfaded"""
    a, b = at(f0), at(f1); x = proc(song[a:b].copy(), a); n = b - a; k = int(xf * SR)
    w = np.ones(n); w[:k] = np.linspace(0, 1, k); w[-k:] = np.linspace(1, 0, k)
    out[a:b] = out[a:b] * (1 - w[:, None]) + x * w[:, None]
# ---- block view (outside time): low-pass and sub drone
def block(x, a):
    n = len(x); t = np.arange(n) / SR; env = np.minimum(1, np.minimum(t / 1.2, (t[-1] - t) / 0.8))[:, None]
    lp = filt(x, 'low', 1400, 2); y = x * (1 - 0.75 * env) + lp * 0.75 * env
    drone = (np.sin(2 * np.pi * 41.2 * t) + 0.4 * np.sin(2 * np.pi * 61.8 * t + 1)) * 0.10 * env[:, 0]
    return y + drone[:, None]
seg(470, 656, block, 0.15)
# ---- tape: wow & flutter as a variable delay; dropouts on kicks
def tape(x, a):
    n = len(x); t = np.arange(n) / SR
    d = 0.004 * np.sin(2 * np.pi * 0.7 * t) + 0.0012 * np.sin(2 * np.pi * 6.3 * t) + 0.0006 * np.sin(2 * np.pi * 13 * t)
    src = a + np.arange(n) - (0.006 + d) * SR; y = np.stack([np.interp(src, np.arange(len(song)), song[:, c]) for c in (0, 1)], 1)
    g = np.ones(n); hf = np.zeros(n)
    for k in kicks:
        if 678 <= k < 732:
            s = at(k) - a; L = int(0.12 * SR); e = np.exp(-np.arange(L) / (0.05 * SR))
            g[s:s + L] = np.minimum(g[s:s + L], 1 - 0.8 * e[:max(0, min(L, n - s))]); hf[s:s + L] = np.maximum(hf[s:s + L], e[:max(0, min(L, n - s))])
    y = y * g[:, None]; dull = filt(y, 'low', 2500); y = y * (1 - hf[:, None]) + dull * hf[:, None]
    hs = (np.sin(2 * np.pi * 29.97 * t) > 0.985) * rng.standard_normal(n) * 0.04   # head switch
    hiss = filt(rng.standard_normal(n), 'high', 4000) * 0.012
    return filt(y, 'high', 60) + (hs + hiss)[:, None]
seg(678, 732, tape)
# ---- CRT: little speaker, the line whine
def crt(x, a):
    n = len(x); t = np.arange(n) / SR
    y = filt(filt(x, 'high', 220), 'low', 5500); y = np.tanh(y * 2.6) / 1.5
    return y + (np.sin(2 * np.pi * 15734 * t) * 0.010)[:, None]
seg(732, 787, crt)
# ---- film: optical track and projector
def film(x, a):
    n = len(x); t = np.arange(n) / SR
    d = 0.0008 * np.sin(2 * np.pi * 9 * t); src = a + np.arange(n) - (0.003 + d) * SR
    y = np.stack([np.interp(src, np.arange(len(song)), song[:, c]) for c in (0, 1)], 1)
    y = filt(filt(y, 'high', 90), 'low', 7000)
    claw = np.zeros(n); L = int(0.008 * SR); click = filt(rng.standard_normal(L), 'band', [1200, 5000]) * np.exp(-np.arange(L) / (0.0015 * SR))
    for s in np.arange(0, n - L, SR / 18): s = int(s); claw[s:s + L] += click * (0.8 + 0.4 * rng.random())
    hiss = filt(rng.standard_normal(n), 'band', [2000, 9000]) * 0.010
    crackle = (rng.random(n) < 0.0004) * rng.standard_normal(n) * 0.12
    return y * 0.9 + (claw * 0.10 + hiss + crackle)[:, None]
seg(787, 841, film)
# ---- print: crushed, copier sweeps
def prin(x, a):
    n = len(x); t = np.arange(n) / SR; q = 2 ** 7
    y = np.round(x * q) / q; hold = 3; y = np.repeat(y[::hold], hold, 0)[:n]
    sweep = np.zeros(n)
    for k in kicks:
        if 841 <= k < 896:
            s = at(k) - a; L = int(0.45 * SR); L = min(L, n - s)
            if L <= 0: continue
            tt = np.arange(L) / SR; nz = filt(rng.standard_normal(L), 'band', [300, 3000]); sweep[s:s + L] += nz * np.sin(np.pi * tt / tt[-1]) ** 2 * 0.10
    flood = np.clip((t - (880 - 841) / FPS) / 0.6, 0, 1)
    hum = np.sin(2 * np.pi * 100 * t) * 0.03 * (0.4 + flood)
    return y * (1 - 0.35 * flood[:, None]) + (sweep + hum)[:, None]
seg(841, 896, prin)
# ---- shelf sweep: duck + rewind scrub (the whole past backward at ~6x)
a, b = at(1266), at(1331); n = b - a; t = np.arange(n) / SR
env = np.sin(np.pi * np.clip(t / (n / SR), 0, 1)) ** 0.7
past = song[:a][::-1]; sp = 6.0 + 3 * env; pos = np.cumsum(sp); pos = pos[pos < len(past) - 1]; m = len(pos)
scrub = np.stack([np.interp(pos, np.arange(len(past)), past[:, c]) for c in (0, 1)], 1); scrub = filt(scrub, 'high', 300)
out[a:b] *= (1 - 0.7 * env)[:, None]; out[a:a + m] += scrub * (0.45 * env[:m])[:, None]
# ---- memory: the first frame returns with the song's first moment
a, b = at(1331), at(1343); n = b - a; L = n + int(0.03 * SR)
first = song[:L] * fade(L, int(0.004 * SR), 0)[:, None]
tail = np.zeros((ns - a, 2)); tail[:L] = first
ir_t = np.arange(int(2.2 * SR)) / SR; ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.55); ir = filt(ir, 'low', 3500); ir /= np.abs(ir).sum() ** 0.5 * 6
cut = np.zeros_like(tail); cut[:n] = first[:n]; cut[n - int(0.005 * SR):n] *= np.linspace(1, 0, int(0.005 * SR))[:, None]
wet = np.stack([signal.fftconvolve(cut[:, c], ir)[:len(cut)] for c in (0, 1)], 1)
out[a:] = cut + wet * 0.5
out[at(1343):] = wet[at(1343) - a:] * 0.5   # hard stop: only the room remains
lim = at(1352); out[lim:] *= np.exp(-np.arange(ns - lim) / (0.4 * SR))[:, None]
sx.write_wav('/home/user/video-editing/now/build/sound.wav', out); print('ok', out.shape, ns / SR)
