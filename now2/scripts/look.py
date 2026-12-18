"""The film's look: a filmic tone curve with deep (not crushed) blacks, restrained saturation in the mids, warm
highlights against cool shadows, highlight halation, and fine luminance grain. One look for every sequence."""
import numpy as np, cv2, functools
W, H = 1920, 1080
XX, YY = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
@functools.lru_cache(maxsize=1)
def vig():
    r = np.sqrt(((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) / 1.414; return (1 - 0.28 * r ** 2.4)[..., None]
def tone(x, black=0.035, contrast=1.28, pivot=0.42):
    x = np.clip((x - black) / (1 - black), 0, None)
    lx = np.log2(np.maximum(x, 1e-4) / pivot) * contrast              # contrast in log space around the pivot
    y = pivot * np.exp2(lx); return np.clip(y / (1 + y * 0.18) * 1.18, 0, 1)   # soft shoulder
def grade(img, sat=0.9, expo=0.92, warm=1.0):
    x = np.clip(img, 0, None) * expo; l = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    x = l[..., None] + (x - l[..., None]) * sat
    lw = np.clip(l, 0, 1)[..., None]
    x = x * (lw * np.array([1.0 + 0.04 * warm, 1.0, 1.0 - 0.05 * warm], np.float32) + (1 - lw) * np.array([0.96, 1.0, 1.05], np.float32))
    return tone(x)
def halation(x, thr=0.78, amt=0.18):
    h = np.clip(x.max(2) - thr, 0, 1); h = cv2.GaussianBlur(h, (0, 0), 14)[..., None]
    return x + h * np.array([1.0, 0.45, 0.2], np.float32) * amt
def grain(x, n, amt=0.022):
    r = np.random.default_rng(n * 7 + 1); g = r.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR); l = x.mean(2, keepdims=True)
    return x + g[..., None] * amt * (0.35 + 0.65 * (1 - np.abs(l - 0.45) * 1.4))
def finish(x, n, vg=True, gr=0.022, hal=0.18):
    x = halation(x, amt=hal) if hal else x
    if vg: x = x * vig()
    return np.clip(grain(x, n, gr), 0, 1)
