"""core: time sampling with motion-compensated interpolation, depth, mattes, music.
tsample(name, s): image whose pixel (x, y) shows the shot at time s(x, y) (fractional frames). Between two frames the
pixel is fetched along the optical flow from both neighbours (DIS), so fractional times do not ghost."""
import numpy as np, cv2, sys, os, functools, json, math
sys.path.insert(0, '/home/user/video-editing/now/scripts'); import vol
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
B = '/home/user/video-editing/now2/build'
W, H, FPS = 1920, 1080, 24000 / 1001
XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
@functools.lru_cache(maxsize=None)
def V(name): return vol.load(name)
def flow_path(name): return f'{B}/flow/{name}.npy'
def build_flow(name):
    os.makedirs(f'{B}/flow', exist_ok=True); v = V(name); T = len(v)
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    out = np.lib.format.open_memmap(flow_path(name), 'w+', np.float16, (T - 1, 540, 960, 2))
    g = lambda i: cv2.cvtColor(cv2.resize(np.asarray(v[i]), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    a = g(0)
    for i in range(T - 1):
        b = g(i + 1); out[i] = dis.calc(a, b, None) * 2; a = b       # in full-res px
    out.flush()
@functools.lru_cache(maxsize=None)
def FL(name): return np.load(flow_path(name), mmap_mode='r') if os.path.exists(flow_path(name)) else None
def _gather(v, k, x, y):
    """bilinear spatial gather from frames k (per pixel) of memmap v; x, y float arrays"""
    x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, H - 1.001); x0 = x.astype(np.int32); y0 = y.astype(np.int32); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    a = v[k, y0, x0].astype(np.float32); b = v[k, y0, x0 + 1].astype(np.float32); c = v[k, y0 + 1, x0].astype(np.float32); d = v[k, y0 + 1, x0 + 1].astype(np.float32)
    return ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy) / 255
def tsample(name, s, dx=None, dy=None, flow=True):
    v = V(name); T = len(v); s = np.clip(np.asarray(s, np.float32), 0, T - 1.0001)
    if s.ndim == 0: s = np.full((H, W), float(s), np.float32)
    k0 = np.floor(s).astype(np.int32); a = s - k0
    x = XX if dx is None else XX + dx; y = YY if dy is None else YY + dy
    F = FL(name) if flow else None
    if F is None or np.all(a < 1e-3):
        A = _gather(v, k0, x, y)
        if np.all(a < 1e-3): return A
        Bm = _gather(v, np.minimum(k0 + 1, T - 1), x, y); return A * (1 - a[..., None]) + Bm * a[..., None]
    hx = np.clip((x * 0.5).astype(np.int32), 0, 959); hy = np.clip((y * 0.5).astype(np.int32), 0, 539)
    f = F[np.minimum(k0, T - 2), hy, hx].astype(np.float32)                       # flow k0 -> k0+1 at this pixel
    A = _gather(v, k0, x - a * f[..., 0], y - a * f[..., 1])
    Bm = _gather(v, np.minimum(k0 + 1, T - 1), x + (1 - a) * f[..., 0], y + (1 - a) * f[..., 1])
    return A * (1 - a[..., None]) + Bm * a[..., None]
@functools.lru_cache(maxsize=None)
def DEP(name): return np.load(f'{B}/depth/{name}.npy', mmap_mode='r')
def depth(name, t, blur=0):
    """relative nearness (0 far .. 1 near) at full res, time-interpolated"""
    d = DEP(name); T = len(d); t = float(np.clip(t, 0, T - 1.001)); k = int(t); a = t - k
    x = d[k].astype(np.float32) * (1 - a) + d[min(k + 1, T - 1)].astype(np.float32) * a
    if blur: x = cv2.GaussianBlur(x, (0, 0), blur)
    return cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC)
@functools.lru_cache(maxsize=None)
def MAT(name): return np.load(f'{B}/matte/{name}.npy', mmap_mode='r')
def matte(name, t):
    m = MAT(name); T = len(m); t = float(np.clip(t, 0, T - 1.001)); k = int(t); a = t - k
    x = m[k].astype(np.float32) * (1 - a) + m[min(k + 1, T - 1)].astype(np.float32) * a
    return cv2.resize(x / 255, (W, H), interpolation=cv2.INTER_LINEAR)
# ---------------------------------------------------------------- music (song time = T0 + film seconds)
T0 = 90.58; BEAT = 0.5662; BAR = BEAT * 4
def tau(n): return n / FPS
def fr(t): return int(round(t * FPS))
def song_t(n): return T0 + n / FPS
@functools.lru_cache(maxsize=1)
def music():
    m = np.load('/home/user/video-editing/now2/build_music_raw.npz'); return {k: m[k] for k in m.files}
def env(n, key='low', lo=None, hi=None):
    m = music(); t = song_t(n); v = np.interp(t, m['t'], m[key]); a = np.log10(m[key] + 1e-9)
    lo = np.percentile(a, 5) if lo is None else lo; hi = np.percentile(a, 98) if hi is None else hi
    return float(np.clip((math.log10(v + 1e-9) - lo) / (hi - lo), 0, 1))
def ease(x): return sx.ease(x)
def ease5(x): return sx.ease5(x)
def smooth(a, b, x): return float(np.clip((x - a) / (b - a), 0, 1)) ** 2 * (3 - 2 * float(np.clip((x - a) / (b - a), 0, 1)))
def lerp(a, b, x): return a + (b - a) * x
