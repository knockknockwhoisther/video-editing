"""NOW IS A SURFACE V2: sound. The song is the clock, but the clock is bent with the picture:
  0-325     B  the song with a faint low-passed echo of its own past that grows as the world falls behind;
               a pressure sweep as the depth front crosses the frame (190-222); spray noise under the skier
  325-587   A  a sub drone and a stretched (granular) shadow of the song grow as the road rises
  587-675      tape-stop: the song decelerates to zero with the image's time; 675-695 silence
  695          the hit: song resumes at 119.56 s at full speed (in phrase), impact thump
  750-846   C  card flutter (density follows the peel), then landing ticks panned left -> right in reading order
  1000-1070 D  inside the trenches: comb-filtered song (8-15 ms slots)
  1127-1215 E  riser; 1215 time stops: the song freezes into a spectral hold until 1283
  1283-1335    near silence: only converging fragment ticks, accelerating; 150 ms of nothing; 1335 downbeat (146.31 s)
  1440         hard stop on a downbeat; title in silence"""
import numpy as np, sys, json
from scipy import signal
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
SR = sx.SR; FPS = sx.FPS; NF = 1480; T0 = 90.58; ns = int(NF / FPS * SR); rng = np.random.default_rng(9)
song = sx.song48()
def at(f): return int(round(f / FPS * SR))
def S(t0, t1): return song[int(t0 * SR):int(t1 * SR)].copy()
def sos(kind, f, o=2): return signal.butter(o, f, kind, fs=SR, output='sos')
def filt(x, kind, f, o=2): return signal.sosfilt(sos(kind, f, o), x, axis=0)
out = np.zeros((ns, 2))
def put(x, f, g=1.0, pan=0.0):
    a = at(f) if not isinstance(f, (np.integer, int)) or True else f; a = at(f); b = min(ns, a + len(x))
    if b <= a: return
    x = x[:b - a]
    if x.ndim == 1: x = np.stack([x * np.sqrt(0.5 * (1 - pan)), x * np.sqrt(0.5 * (1 + pan))], 1) * 1.41
    out[a:b] += x * g
def st(n): return T0 + n / FPS                     # song time of film frame n (where the clock is not bent)
def ramp(n, a, b):
    t = np.arange(n) / SR; return np.clip((t - a) / max(b - a, 1e-6), 0, 1)
# ---------------- B: 0-325
x = S(st(0), st(325)); L = len(x); n_ = np.arange(L) / SR * FPS
lagA = np.clip((n_ - 40) / 95, 0, 1)                                   # mirrors the depth lag
echo = np.zeros_like(x); d = int(0.42 * SR); echo[d:] = x[:-d]; echo = filt(echo, 'low', 1800)
x = x + echo * (0.32 * lagA)[:, None]
put(x, 0)
nn = at(222) - at(190); tt = np.arange(nn) / SR; sweep = filt(rng.standard_normal(nn), 'band', [300, 5000]) * np.sin(np.pi * tt / tt[-1]) ** 2
put(sweep * 0.10, 190)
nn = at(325) - at(205); spray = filt(rng.standard_normal((nn, 2)), 'band', [1800, 9000]) * 0.035 * np.minimum(1, np.arange(nn) / SR / 0.6)[:, None]
put(spray, 205)
# ---------------- A: 325-587 (+ drone, granular shadow)
put(S(st(325), st(587)), 325)
nn = at(587) - at(325); tt = np.arange(nn) / SR; grow = np.clip(tt / tt[-1], 0, 1) ** 1.5
drone = (np.sin(2 * np.pi * 38.9 * tt) + 0.35 * np.sin(2 * np.pi * 58.3 * tt + 1)) * grow
put(drone * 0.12, 325)
src = S(st(300), st(330)).mean(1); g_len = int(0.09 * SR); gran = np.zeros(nn); pos = 0.0
for i in range(0, nn - g_len, g_len // 3):           # time-stretched shadow: grains advance 8x slower than real time
    s0 = int(pos) % (len(src) - g_len); gran[i:i + g_len] += src[s0:s0 + g_len] * np.hanning(g_len); pos += g_len / 3 / 8
gran = filt(gran, 'low', 2500) * grow
put(np.stack([gran, np.roll(gran, 900)], 1) * 0.20, 325)
# ---------------- break: tape-stop 587-675, silence to 695
nn = at(675) - at(587); u = np.arange(nn) / nn; rate = (1 - u) ** 1.6; posn = np.cumsum(rate)
seg = S(st(587), st(587) + posn[-1] / SR + 0.2); ts = np.stack([np.interp(posn, np.arange(len(seg)), seg[:, c]) for c in (0, 1)], 1)
ts = filt(ts, 'low', 6000) * np.minimum(1, (1 - u) * 6)[:, None]
put(ts, 587)
# ---------------- C: 695 hit, song resumes at 119.56
put(S(119.56 - (695 - 695) / FPS, 119.56 + (908 - 695) / FPS), 695)
nn = int(1.4 * SR); tt = np.arange(nn) / SR
thump = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-tt / 0.25) + 32) / SR) * np.exp(-tt / 0.35) + filt(rng.standard_normal(nn), 'low', 900) * np.exp(-tt / 0.05) * 0.6
put(thump * 0.55, 695)
for f0 in np.arange(752, 846, 0.6):                    # card flutter: short paper ticks, density follows the peel
    dens = np.clip((f0 - 752) / 40, 0, 1) * np.clip((846 - f0) / 30, 0, 1)
    if rng.random() < 0.15 + 0.85 * dens:
        L_ = int(0.012 * SR); clk = filt(rng.standard_normal(L_), 'band', [1500, 7000]) * np.exp(-np.arange(L_) / (0.002 * SR))
        put(clk * (0.05 + 0.06 * rng.random()), f0, pan=rng.uniform(-0.9, 0.9))
for i in range(160):                                    # landing ticks, left -> right in reading order
    f0 = 846 + i / 160 * 34 + 16 + rng.uniform(-0.3, 0.3)
    L_ = int(0.02 * SR); tk = np.sin(2 * np.pi * rng.uniform(1800, 2600) * np.arange(L_) / SR) * np.exp(-np.arange(L_) / (0.004 * SR))
    put(tk * 0.06, f0, pan=-0.85 + 1.7 * i / 160)
# ---------------- D: 908-1127 with trench comb 1000-1070
x = S(st(908) - (908 - 908) / FPS + 0.0, st(1127)); x = S(128.47, 128.47 + (1127 - 908) / FPS)
a, b = at(1000) - at(908), at(1070) - at(908); seg = x[a:b].copy(); comb = seg.copy()
for dly, gg in ((0.009, 0.5), (0.0135, 0.35)):
    k = int(dly * SR); comb[k:] += seg[:-k] * gg
w = np.sin(np.pi * np.arange(b - a) / (b - a)) ** 2; x[a:b] = seg * (1 - 0.7 * w[:, None]) + comb * 0.7 * w[:, None] / 1.6
put(x, 908)
# ---------------- E: 1127-1215 riser; freeze 1215-1283; ticks 1283-1335
tE = 128.47 + (1127 - 908) / FPS
x = S(tE, tE + (1215 - 1127) / FPS); put(x, 1127)
nn = at(1215) - at(1127); tt = np.arange(nn) / SR; riser = filt(rng.standard_normal(nn), 'band', [600, 9000]) * (tt / tt[-1]) ** 2.5
put(riser * 0.10, 1127)
# spectral freeze: the STFT frame at the freeze, held with drifting phase
f_, t_, Z = signal.stft(S(tE + (1215 - 1127) / FPS - 0.25, tE + (1215 - 1127) / FPS).mean(1), SR, nperseg=4096)
mag = np.abs(Z[:, -3]); nh = at(1283) - at(1215); hop = 1024; nfr = nh // hop + 4
ph = rng.uniform(0, 2 * np.pi, (len(mag), nfr)); Zf = mag[:, None] * np.exp(1j * ph)
_, fz = signal.istft(Zf, SR, nperseg=4096, noverlap=4096 - hop); fz = fz[:nh] / (np.abs(fz).max() + 1e-9)
env = np.minimum(1, np.arange(nh) / (0.03 * SR)) * np.clip((nh - np.arange(nh)) / (0.5 * SR), 0, 1)
put(np.stack([fz, np.roll(fz, 300)], 1) * env[:, None] * 0.22, 1215)
ticks = []
for i in range(220):                                    # converging fragments, accelerating toward the downbeat
    u = (i / 220) ** 0.55; f0 = 1283 + u * (1335 - 1283 - 4)
    L_ = int(0.008 * SR); tk = filt(rng.standard_normal(L_), 'band', [3000, 11000]) * np.exp(-np.arange(L_) / (0.0012 * SR))
    put(tk * (0.04 + 0.09 * u), f0, pan=rng.uniform(-1, 1))
# ---------------- 1335 downbeat: the song in the present until the hard stop at 1440
x = S(146.31, 146.31 + (1440 - 1335) / FPS); x[-int(0.004 * SR):] *= np.linspace(1, 0, int(0.004 * SR))[:, None]
put(x, 1335)
ir_t = np.arange(int(2.0 * SR)) / SR; ir = filt(rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.5), 'low', 3000); ir /= np.abs(ir).sum() ** 0.5 * 7
tail = np.stack([signal.fftconvolve(x[-int(0.3 * SR):, c], ir) for c in (0, 1)], 1)
put(tail[int(0.3 * SR):] * 0.5, 1440)
out = np.tanh(out * 1.1) / 1.1
sx.write_wav('/home/user/video-editing/now2/build/sound.wav', out); print('ok', out.shape)
