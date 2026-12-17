"""Audio: music window, footage engine audio, synthesised sound design, automation, limiter."""
import os, subprocess
import numpy as np
from scipy import signal
from .core import ROOT, SRC

SR = 48000
MUSIC = os.path.join(ROOT, "source", "audio", "gangsta_gangsta.mp3")


def load(path, t0, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-t", f"{dur:.4f}", "-i", path, "-ac", "2",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(round(dur * SR))
    if len(a) < n:
        a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
    return a[:n]


def footage(t0, dur, fade=0.03):
    a = load(SRC, t0, dur)
    return fades(a, fade, fade)


def fades(a, fin, fout):
    a = a.copy()
    ni, no = int(fin * SR), int(fout * SR)
    if ni:
        a[:ni] *= np.linspace(0, 1, ni)[:, None]
    if no:
        a[-no:] *= np.linspace(1, 0, no)[:, None]
    return a


def stereo(m, pan=0.0):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    return np.stack([m * l, m * r], axis=1).astype(np.float32) * np.sqrt(2)


def _noise(n, seed=0, color="pink"):
    rng = np.random.default_rng(seed)
    w = rng.standard_normal(n).astype(np.float32)
    if color == "white":
        return w
    b, a = [0.049922035, -0.095993537, 0.050612699, -0.004408786], [1, -2.494956002, 2.017265875, -0.522189400]
    p = signal.lfilter(b, a, w).astype(np.float32)
    return p / (np.abs(p).max() + 1e-9)


def _bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def _lp(x, f, order=4):
    sos = signal.butter(order, f, btype="low", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0).astype(np.float32)


# ---------------------------------------------------------------- sound design
def sub_impact(dur=1.6, f0=95, f1=34, seed=1):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 9)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 2.6)
    click = _lp(_noise(n, seed, "white"), 2500, 2) * np.exp(-t * 60) * 0.9
    knock = _bp(_noise(n, seed + 1, "white"), 120, 900) * np.exp(-t * 18) * 1.6
    x = np.tanh((body * 1.2 + click + knock) * 1.4) * 0.9
    return stereo(x)


def riser(dur=1.2, seed=2):
    n = int(dur * SR); t = np.arange(n) / SR
    env = (t / dur) ** 2.4
    nz = _noise(n, seed)
    # sweep a band upward by filtering short blocks
    out = np.zeros(n, np.float32); blk = 1024
    for i in range(0, n, blk):
        c = 300 + 5200 * (i / n) ** 1.6
        seg = nz[max(0, i - 2048):i + blk]
        y = _bp(seg, c * 0.7, min(c * 1.4, SR / 2 - 100))[-min(blk, n - i):]
        out[i:i + len(y)] = y
    tone = np.sin(2 * np.pi * np.cumsum(180 + 700 * (t / dur) ** 2) / SR) * 0.25
    x = (out / (np.abs(out).max() + 1e-9) + tone) * env
    return np.stack([x * 0.9, x * 0.9], 1).astype(np.float32)


def reverse_impact(dur=0.7, seed=3):
    n = int(dur * SR); t = np.arange(n) / SR
    tail = _bp(_noise(n, seed), 200, 6000) * np.exp(-t * 4.5) + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 3) * 0.8
    x = tail[::-1] * 0.8
    return stereo(x)


def whoosh(dur=0.45, seed=4, pan_from=-0.7, pan_to=0.7):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6
    nz = _noise(n, seed)
    lo = _bp(nz, 250, 1800); hi = _bp(nz, 1800, 9000)
    mixk = np.clip(t / dur * 2, 0, 1)
    x = (lo * (1 - mixk) + hi * mixk) * env
    x /= np.abs(x).max() + 1e-9
    pans = np.linspace(pan_from, pan_to, n)
    l, r = np.cos((pans + 1) * np.pi / 4), np.sin((pans + 1) * np.pi / 4)
    return (np.stack([x * l, x * r], 1) * 1.2).astype(np.float32)


def tick(dur=0.09, seed=5):
    n = int(dur * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 3150 * t) * 0.6 + np.sin(2 * np.pi * 5230 * t) * 0.4) * np.exp(-t * 85)
    x += _bp(_noise(n, seed, "white"), 2000, 9000) * np.exp(-t * 140) * 0.7
    return stereo(x * 0.8)


def shutter(seed=6):
    a = tick(0.06, seed); b = tick(0.08, seed + 1) * 0.8
    out = np.zeros((int(0.12 * SR), 2), np.float32)
    out[:len(a)] += a
    o = int(0.035 * SR); out[o:o + len(b)] += b
    return out


def crack(dur=0.32, seed=7):
    n = int(dur * SR); t = np.arange(n) / SR
    x = _noise(n, seed, "white") * np.exp(-t * 22)
    x = np.tanh(x * 6) * 0.7 + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 9) * 0.9
    return stereo(x * 0.9)


def ping(dur=0.6, f=1760, seed=8, pan=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    partials = [(1.0, 1.0), (2.76, 0.5), (5.4, 0.25), (8.9, 0.12)]
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (6 + 5 * r)) for r, a in partials)
    x += _bp(_noise(n, seed, "white"), 3000, 12000) * np.exp(-t * 120) * 0.4
    return stereo(x * 0.35, pan)


# ---------------------------------------------------------------- mixer
class Mix:
    def __init__(self, dur):
        self.n = int(round(dur * SR))
        self.bus = {"music": np.zeros((self.n, 2), np.float32), "fx": np.zeros((self.n, 2), np.float32),
                    "eng": np.zeros((self.n, 2), np.float32)}

    def add(self, bus, t, x, gain_db=0.0):
        i = int(round(t * SR))
        if i < 0:
            x = x[-i:]; i = 0
        j = min(self.n, i + len(x))
        if j > i:
            self.bus[bus][i:j] += x[:j - i] * (10 ** (gain_db / 20))

    def lowpass_window(self, bus, t0, t1, f=420, xf=0.03):
        """Low-pass a time window with short crossfades (used for the crash 'breath')."""
        a = self.bus[bus]
        filt = _lp(a, f, 4) * 1.6
        env = np.zeros(self.n, np.float32)
        i0, i1, k = int(t0 * SR), int(t1 * SR), int(xf * SR)
        env[i0:i1] = 1
        env[max(0, i0 - k):i0] = np.linspace(0, 1, i0 - max(0, i0 - k))
        env[i1:i1 + k] = np.linspace(1, 0, len(env[i1:i1 + k]))
        self.bus[bus] = a * (1 - env[:, None]) + filt * env[:, None]

    def cut_after(self, bus, t, fade=0.008):
        i = int(t * SR); k = int(fade * SR)
        self.bus[bus][i:i + k] *= np.linspace(1, 0, len(self.bus[bus][i:i + k]))[:, None]
        self.bus[bus][i + k:] = 0

    def render(self, gains=None):
        gains = gains or {"music": 0.0, "fx": 0.0, "eng": 0.0}
        x = sum(self.bus[k] * 10 ** (gains.get(k, 0) / 20) for k in self.bus)
        return limiter(x)


def limiter(x, ceiling=0.89, attack=0.002, release=0.12):
    """Look-ahead peak limiter (no clipping)."""
    peak = np.abs(x).max(axis=1)
    la = int(attack * SR)
    need = np.minimum(1.0, ceiling / np.maximum(peak, 1e-9))
    # look-ahead: minimum over the next `la` samples
    from scipy.ndimage import minimum_filter1d
    need = minimum_filter1d(need, size=2 * la + 1, origin=-la)
    g = np.empty_like(need); cur = 1.0
    rel = np.exp(-1 / (release * SR))
    for i in range(len(need)):
        cur = need[i] if need[i] < cur else need[i] + (cur - need[i]) * rel
        g[i] = cur
    return (x * g[:, None]).astype(np.float32)


def write_wav(path, x):
    import wave
    y = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())
