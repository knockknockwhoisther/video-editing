"""ZINDAGI sound design + mix (48 kHz stereo float), all synthesized/processed here with numpy/scipy.
Layers: song (2:58.20 -> hard stop on the 3:38.52 downbeat + tail), source engine (varispeed through the
picture's own speed ramps, HPF 180 Hz), flow-driven air bed, spray, tyre squeal, three whips, release impact,
pencil strokes for notation draw-ons, paper ticks on the stab windows, room tone. Writes build/audio/*.wav."""
import numpy as np, json, os, subprocess, soundfile as sf, csv
from scipy import signal
import zcore as Z, film_a as A, film_b as FB, film_c as C
SR = 48000; R = Z.ROOT; os.makedirs(f'{R}/build/audio', exist_ok=True)
NF = C.TAIL_END; DUR = NF / Z.FPS + 0.6; N = int(DUR * SR)
rng = np.random.default_rng(11)
def t2s(t): return int(round(t * SR))
def f2s(f): return t2s(f / Z.FPS)

# ---------------------------------------------------------------- what is on screen, per film frame
FLOW = {}
for r in csv.DictReader(open(f'{R}/analysis/frame_metrics.csv')): FLOW[int(r['f'])] = float(r['flow'])
def onscreen(n):
    """-> (kind, src_pos, speed)."""
    if n < A.F_STAB[0]: return ('open', None, 0)
    if n < A.F_CNT[0]: return ('page', None, 0)
    if n < A.F_DROP: return ('freeze', None, 0)
    for c in FB.CLIPS:
        if c.f0 <= n < c.f1: p, s = c.ramp.at(n - c.f0); return ('clip', p, s)
    for s_ in C.SHOTS:
        if isinstance(s_, tuple):
            if s_[1] <= n < s_[2]:
                if s_[0] == 'ring': p, s = C.SPIRAL.ramp.at(n - C.SPIRAL.f0); return ('clip', p, s)
                return (s_[0], None, 0)
        elif s_.f0 <= n < s_.f1: p, s = s_.ramp.at(n - s_.f0); return ('clip', p, s)
    return ('end', None, 0)
MAP = [onscreen(n) for n in range(NF)]
def is_car(p):   # source ranges where the car is the subject (engine audio is motivated)
    return p is not None and any(a <= p <= b for a, b in ((50, 310), (740, 1000), (1006, 1115), (900, 945)))
def is_water(p): return p is not None and 465 <= p <= 739

# ---------------------------------------------------------------- helpers
def bp(x, lo, hi, order=2): return signal.sosfilt(signal.butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)
def hp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'high', fs=SR, output='sos'), x)
def lp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'low', fs=SR, output='sos'), x)
def env_from_frames(vals):  # per-film-frame values -> per-sample smooth envelope
    t = np.arange(N) / SR; fx = np.arange(len(vals)) / Z.FPS
    e = np.interp(t, fx, vals, right=0); k = int(0.04 * SR); return np.convolve(e, np.ones(k) / k, 'same')
def pink(n):
    w = rng.standard_normal(n); b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]; a = [1, -2.494956002, 2.017265875, -0.522189400]
    return signal.lfilter(b, a, w)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def place(bus, x, start, gain=1.0):
    s = max(0, start); e = min(N, start + len(x)); bus[s:e] += x[:e - s] * gain
def stereo(x, width=0.25):
    d = int(0.011 * SR); r = np.concatenate([np.zeros(d), x[:-d]]); return np.stack([x * (1 - width / 2) + r * width / 2, r * (1 - width / 2) + x * width / 2], 1)
def db(v): return 10 ** (v / 20)

# ---------------------------------------------------------------- 1. song
song, ssr = sf.read(f'{R}/build/audio/song_full_48k.wav') if os.path.exists(f'{R}/build/audio/song_full_48k.wav') else (None, None)
if song is None:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', Z.SONG, '-ar', str(SR), '-ac', '2', f'{R}/build/audio/song_full_48k.wav'], check=True)
    song, ssr = sf.read(f'{R}/build/audio/song_full_48k.wav')
S_IN, S_OUT = 178.20, 218.525 + 0.33           # keep the final downbeat's transient + 0.33 s, then fade
seg = song[t2s(S_IN):t2s(S_OUT)].copy()
fo = t2s(0.22); seg[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 2
seg[:t2s(0.02)] *= np.linspace(0, 1, t2s(0.02))[:, None]
SONG = np.zeros((N, 2)); place(SONG, seg, t2s(1.0))
# designed tail: the last downbeat (0.45 s) through a synthetic hall (exponentially decaying filtered noise IR)
last = song[t2s(218.525 - 0.01):t2s(218.525 + 0.45)].copy()
ir_t = np.arange(t2s(3.2)) / SR; ir = rng.standard_normal((len(ir_t), 2)) * np.exp(-ir_t / 0.75)[:, None]
ir = np.stack([lp(ir[:, 0], 5000), lp(ir[:, 1], 4500)], 1)
tail = np.stack([signal.fftconvolve(last[:, c], ir[:, c]) for c in range(2)], 1); tail = tail / np.abs(tail).max() * 0.22
place(SONG, tail, t2s(1.0 + 218.525 - S_IN))

# ---------------------------------------------------------------- 2. source engine, varispeed through the picture ramps
src, _ = sf.read(f'{R}/cache/src_audio.wav')
srcm = hp(src.mean(1), 180, 4)                    # remove the source edit's own bass/kick region
ENG = np.zeros(N); pos_s = np.zeros(NF); gate = np.zeros(NF)
for n, (k, p, s) in enumerate(MAP):
    if k == 'clip' and is_car(p): pos_s[n] = p / Z.FPS; gate[n] = 1
gate_e = env_from_frames(gate)
t = np.arange(N) / SR; fx = np.arange(NF) / Z.FPS
# per-sample source time: integrate the frame mapping linearly between frames (varispeed: pitch follows speed)
src_t = np.interp(t, fx, pos_s)
valid = gate_e > 0.001
ENG[valid] = np.interp(src_t[valid], np.arange(len(srcm)) / SR, srcm)
ENG *= gate_e

# ---------------------------------------------------------------- 3. air bed driven by on-screen optical-flow speed
air_v = np.zeros(NF)
for n, (k, p, s) in enumerate(MAP):
    if k == 'clip': air_v[n] = min(1.5, FLOW.get(int(p), 2) * max(s, 0.3) / 6.0)
    elif k == 'open': air_v[n] = 0.18
    elif k == 'page': air_v[n] = 0.10
    elif k == 'freeze': air_v[n] = 0.04            # stillness: the air nearly stops on the held counts
    elif k == 'duet': air_v[n] = 0.25
    elif k == 'white': air_v[n] = 0.7
    elif k == 'end': air_v[n] = 0.0
ae = env_from_frames(air_v)
air = pink(N); air_lo = lp(air, 700); air_hi = bp(air, 1200, 6000)
AIR = norm(air_lo) * ae * 0.55 + norm(air_hi) * ae ** 1.6 * 0.35

# ---------------------------------------------------------------- 4. water spray (wake shots + duet water panel)
wv = np.array([1.0 if (k == 'clip' and is_water(p) and p >= 524) else (0.6 if k == 'duet' else (0.9 if k == 'white' else 0)) for k, p, s in MAP])
we = env_from_frames(wv)
crackle = rng.standard_normal(N) * (rng.random(N) < 0.02) * 3
SPRAY = norm(hp(pink(N) * 0.6 + crackle, 1800, 4)) * we * 0.5
# marsh: low water rush only
mv = np.array([1.0 if (k == 'clip' and p is not None and 465 <= p < 524) else 0 for k, p, s in MAP])
MARSH = norm(bp(pink(N), 200, 1500)) * env_from_frames(mv) * 0.35

# ---------------------------------------------------------------- 5. tyre squeal + smoke hiss on the doughnut
tv = np.array([1.0 if (k == 'clip' and p is not None and 137 <= p <= 217) else 0 for k, p, s in MAP])
te = env_from_frames(tv); wob = 1 + 0.08 * np.sin(2 * np.pi * 5.3 * t) + 0.04 * np.sin(2 * np.pi * 11.1 * t)
base = rng.standard_normal(N)
sq = np.zeros(N)
for fc, g in ((920, 1.0), (1840, 0.5), (2760, 0.25)):
    sq += bp(base, fc * 0.97, fc * 1.03, 2) * g
sq = norm(sq * wob)
TYRE = sq * te * 0.28 + norm(bp(pink(N), 3000, 9000)) * te * 0.18

# ---------------------------------------------------------------- 6. one-shots
FX = np.zeros(N)
def whoosh(dur, f0, f1, peak=0.6):
    n_ = t2s(dur); x = rng.standard_normal(n_); out = np.zeros(n_); seg_ = 512
    fcs = np.geomspace(f0, f1, n_ // seg_ + 1)
    for i in range(0, n_, seg_):
        fc = fcs[i // seg_]; sos = signal.butter(2, [fc * 0.7, fc * 1.4], 'band', fs=SR, output='sos')
        out[i:i + seg_] = signal.sosfilt(sos, x[max(0, i - 2048):i + seg_])[-len(out[i:i + seg_]):]
    e = np.sin(np.linspace(0, np.pi, n_)) ** 1.5; e = e * (np.linspace(0, 1, n_) ** 0.6 if peak > 0.5 else 1)
    return norm(out * e)
def impact(dur=0.9):
    n_ = t2s(dur); tt = np.arange(n_) / SR; f = 72 * np.exp(-tt / 0.25) + 38
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.32)
    click = lp(rng.standard_normal(n_), 2500) * np.exp(-tt / 0.012) * 0.4
    return norm(body + click)
def pencil(dur):
    n_ = t2s(dur); x = bp(rng.standard_normal(n_), 2500, 7500, 2)
    grain = (1 + 0.8 * np.sign(np.sin(2 * np.pi * np.cumsum(rng.uniform(25, 60, n_)) / SR)))   # stroke texture
    e = np.minimum(1, np.linspace(0, 6, n_)) * np.linspace(1, 0.4, n_) * (np.linspace(1, 0, n_) > 0.02)
    return norm(x * grain * e)
def tick():
    n_ = t2s(0.05); tt = np.arange(n_) / SR; return norm(bp(rng.standard_normal(n_), 1500, 6000) * np.exp(-tt / 0.006))
# release on ONE: sub impact + air burst
place(FX, impact(), f2s(A.F_DROP), 0.9)
place(FX, whoosh(0.5, 3000, 600), f2s(A.F_DROP) - t2s(0.02), 0.25)
# whips (only where the picture whips): S02 chicane whip, S16 orange whip, S18a road whip
for f_, d_ in ((FB.B(2) + 7, 0.55), (C.B(40) + 6, 0.7), (C.B(49) + 2, 0.6)):
    place(FX, whoosh(d_, 300, 4000), f2s(f_), 0.32)
# white → white swell, stadium dive wind swell
place(FX, whoosh(1.4, 200, 1500, 0.3), f2s(C.B(26) + 4), 0.22)
place(FX, whoosh(2.0, 150, 900, 0.3), f2s(C.B(32) + 6), 0.20)
# pencil strokes where notation draws
for f_, d_ in [(A.F_CNT[i], 0.5) for i in range(4)] + [(C.B(10), 0.45), (C.B(20), 0.45), (C.B(36), 0.6), (C.B(13), 0.6), (C.END + 2, 0.95)]:
    place(FX, pencil(d_), f2s(f_), 0.20)
# paper ticks on each stab window, and the final vermilion dot
for f_ in A.F_STAB: place(FX, tick(), f2s(f_), 0.25)
place(FX, tick(), f2s(C.END + 24), 0.3)

# ---------------------------------------------------------------- 7. room tone (end card / opening)
rv = np.array([1.0 if k in ('open', 'end') else 0.25 for k, p, s in MAP]); ROOM = norm(lp(pink(N), 400)) * env_from_frames(rv) * 0.05

# ---------------------------------------------------------------- mix
song_env = np.abs(SONG.mean(1)); duck = lp(song_env, 8); duck = 1 - 0.45 * np.clip(duck / (duck.max() + 1e-9) * 2.2, 0, 1)  # SFX dip under loud song moments
ENG_n = norm(ENG); sfx_mono = (ENG_n * db(-12) + AIR * db(-12) + SPRAY * db(-14) + MARSH * db(-17) + TYRE * db(-15)) * duck + FX * db(-7) + ROOM
SFX = stereo(sfx_mono, 0.35)
MIX = SONG * db(-1.5) + SFX
for name, x in (('song', SONG), ('sfx', SFX), ('engine', stereo(ENG_n)), ('mix_premaster', MIX)):
    sf.write(f'{R}/build/audio/{name}.wav', x.astype(np.float32), SR, subtype='FLOAT')
# master: loudness-normalise to -14 LUFS integrated, true-peak limit -1 dBTP
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{R}/build/audio/mix_premaster.wav', '-af',
                'loudnorm=I=-14:TP=-1.0:LRA=11:linear=true,alimiter=limit=0.89:level=false', '-ar', str(SR), '-c:a', 'pcm_s24le',
                f'{R}/build/audio/mix_master.wav'], check=True)
print('wrote', N / SR, 's')
