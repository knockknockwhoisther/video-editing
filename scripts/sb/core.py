"""Core of the superbike compositor: footage access, super-resolution, layout, colour, effects.

All geometry is expressed in final-frame units (1080 x 1920). A render `scale` (0.5 for previews)
multiplies every pixel size, so previews and the final share one code path.
"""
import os, subprocess, functools, hashlib, json
import numpy as np, cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "source", "footage", "superbike_footage_640x268.mp4")
CACHE = os.environ.get("SB_CACHE", "/tmp/claude-0/s/636408174167/scratchpad/sb_cache")
os.makedirs(CACHE, exist_ok=True)
W, H, FPS = 1080, 1920, 30
SRC_FPS = 24
SW, SH = 640, 268


# ---------------------------------------------------------------- footage
@functools.lru_cache(maxsize=64)
def _decode(t0, t1, fps, media=None):
    """Decode a source range to RGB uint8 frames. fps>24 => motion-interpolated (for slow motion).
    t0, t1 are LOGICAL source times.  media=None: the original file (unchanged behaviour).  media=(path, w, h, offset_s)
    from the ONE LINE media registry (one_line/_lib/media.py): decoded from that file at t + offset_s, native size."""
    path, sw, sh, off = (SRC, SW, SH, 0.0) if media is None else media
    tag = f"{t0:.3f}-{t1:.3f}-{fps}" if media is None else f"{t0:.3f}-{t1:.3f}-{fps}-{path}-{sw}x{sh}-{off:.5f}"
    key = hashlib.md5(tag.encode()).hexdigest()[:12]
    p = os.path.join(CACHE, f"src_{key}.npy")
    if os.path.exists(p):
        return np.load(p, mmap_mode="r")
    vf = f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if fps != SRC_FPS else "null"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0 + off:.4f}", "-t", f"{t1 - t0:.3f}", "-i", path,
                          "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, sh, sw, 3)
    tmp = p + f".{os.getpid()}.tmp.npy"
    np.save(tmp, arr); os.replace(tmp, p)
    return np.load(p, mmap_mode="r")


class Clip:
    """A window onto the source. src_time(u) maps shot-local seconds -> source seconds.
    media: None (original file) or (path, w, h, offset_s) resolved from the media registry."""

    def __init__(self, t_in, t_out, smooth=False, media=None):
        self.t_in, self.t_out = t_in, t_out
        self.fps = 96 if smooth else SRC_FPS
        self.pad0 = max(0.0, t_in - 0.5)
        self.pad1 = t_out + 0.5
        self.media = media

    def frame(self, src_t):
        arr = _decode(round(self.pad0, 3), round(self.pad1, 3), self.fps, self.media)
        i = int(round((src_t - self.pad0) * self.fps))
        i = min(max(i, 0), len(arr) - 1)
        if self.media is None:
            return np.asarray(arr[i])
        # registry media: the same source frame is returned as the same (read-only) array object, so graded results
        # downstream can be memoised by identity (Phase 3 render optimisation; pixels are unchanged)
        k = (round(self.pad0, 3), round(self.pad1, 3), self.fps, self.media, i)
        f = _FRAMES.get(k)
        if f is None:
            f = np.asarray(arr[i]); f.flags.writeable = False
            _FRAMES[k] = f
            if len(_FRAMES) > 2048:
                _FRAMES.pop(next(iter(_FRAMES)))
        return f


_FRAMES = {}


_SR = {}


def _sr_model(factor):
    if factor not in _SR:
        m = cv2.dnn_superres.DnnSuperResImpl_create()
        m.readModel(os.path.join(ROOT, "graphics", "models", f"FSRCNN_x{factor}.pb"))
        m.setModel("fsrcnn", factor)
        _SR[factor] = m
    return _SR[factor]


@functools.lru_cache(maxsize=96)
def _sr_cached(key, factor):
    img = _SR_PENDING.pop(key)
    out = _sr_model(factor).upsample(img[..., ::-1].copy())[..., ::-1]
    return out


_SR_PENDING = {}


def upres(img, need_scale):
    """Learned super-resolution (FSRCNN) when the frame will be enlarged > 1.3x."""
    if need_scale <= 1.3:
        return img
    factor = 2 if need_scale <= 2.6 else 4
    key = hashlib.md5(img.tobytes()[::97]).hexdigest() + str(img.shape)
    _SR_PENDING[key] = img
    return _sr_cached(key, factor)


def edsr(img):
    """Slow, high-quality x4 for single freeze frames."""
    key = hashlib.md5(img.tobytes()).hexdigest()[:16]
    p = os.path.join(CACHE, f"edsr_{key}.png")
    if os.path.exists(p):
        return cv2.imread(p)[..., ::-1]
    m = cv2.dnn_superres.DnnSuperResImpl_create()
    m.readModel(os.path.join(ROOT, "graphics", "models", "EDSR_x4.pb")); m.setModel("edsr", 4)
    out = m.upsample(img[..., ::-1].copy())
    cv2.imwrite(p, out)
    return out[..., ::-1]


# ---------------------------------------------------------------- layout
def cover(img, ow, oh, cx=0.5, cy=0.5, zoom=1.0, angle=0.0, contain=False, sr=True, pre_sr=None):
    """Place a source image into an (ow, oh) box, filling it (cover) around source point (cx, cy),
    with extra zoom and rotation. Returns float32 RGB 0..1. Uses affine warp (sub-pixel, smooth)."""
    sh, sw = img.shape[:2]
    base = max(ow / sw, oh / sh) if not contain else min(ow / sw, oh / sh)
    s = base * zoom
    if sr and pre_sr is None:
        up = upres(img, s)
    else:
        up = pre_sr if pre_sr is not None else img
    k = up.shape[1] / sw
    s2 = s / k
    # clamp centre so the box stays filled
    half_w, half_h = ow / (2 * s), oh / (2 * s)
    if not contain and angle == 0:
        cx = min(max(cx * sw, half_w), sw - half_w) / sw if sw > 2 * half_w else 0.5
        cy = min(max(cy * sh, half_h), sh - half_h) / sh if sh > 2 * half_h else 0.5
    M = cv2.getRotationMatrix2D((cx * sw * k, cy * sh * k), angle, s2)
    M[0, 2] += ow / 2 - cx * sw * k
    M[1, 2] += oh / 2 - cy * sh * k
    out = cv2.warpAffine(up, M, (int(ow), int(oh)), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out.astype(np.float32) / 255.0


def paste(canvas, img, x, y, mask=None, opacity=1.0, mode="normal"):
    """Composite img (float RGB) onto canvas at integer (x, y) with optional float mask (h, w)."""
    H_, W_ = canvas.shape[:2]
    h, w = img.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0:
        return canvas
    src = img[y0 - y:y1 - y, x0 - x:x1 - x]
    a = np.full(src.shape[:2], opacity, np.float32) if mask is None else mask[y0 - y:y1 - y, x0 - x:x1 - x] * opacity
    a = a[..., None]
    dst = canvas[y0:y1, x0:x1]
    if mode == "screen":
        mix = 1 - (1 - dst) * (1 - src)
    elif mode == "multiply":
        mix = dst * src
    elif mode == "add":
        mix = np.clip(dst + src, 0, 1)
    else:
        mix = src
    canvas[y0:y1, x0:x1] = dst * (1 - a) + mix * a
    return canvas


# ---------------------------------------------------------------- colour
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)
RED = np.array([225, 6, 60], np.float32) / 255.0


def _curve(x, contrast=1.0, pivot=0.45, lift=0.0, gain=1.0):
    x = np.clip(x, 0, 1)
    y = pivot + (x - pivot) * contrast
    # soft shoulder/toe
    y = np.where(y > 0.85, 0.85 + (1 - np.exp(-(y - 0.85) * 5)) * 0.15, y)
    y = np.where(y < 0.06, 0.06 * np.exp((y - 0.06) * 12), y)
    return np.clip(lift + y * (gain - lift), 0, 1)


def grade_mono(img, contrast=1.35, keep=None):
    """Rich B&W. keep='red' or 'flame' preserves those hues in colour."""
    l = img @ LUMA
    m = _curve(l, contrast=contrast, pivot=0.42, lift=0.015)
    out = np.repeat(m[..., None], 3, axis=2)
    if keep:
        hsv = cv2.cvtColor((np.clip(img, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
        h, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
        if keep == "red":
            hm = np.clip(1 - np.minimum(np.abs(h - 0), np.abs(h - 180)) / 10, 0, 1)
        else:  # flame: orange-yellow
            hm = np.clip(1 - np.abs(h - 15) / 12, 0, 1) * (v > 0.55)
        a = cv2.GaussianBlur((hm * np.clip((s - 0.35) * 3, 0, 1)).astype(np.float32), (0, 0), 1.2)[..., None]
        col = np.clip(img * 1.1, 0, 1)
        out = out * (1 - a) + col * a
    return out


def grade_heat(img, warmth=1.0, sat=0.92, contrast=1.12):
    l = img @ LUMA
    g = np.clip(img, 0, 1)
    # saturation
    g = l[..., None] + (g - l[..., None]) * sat
    # contrast on luma, keep hue
    nl = _curve(l, contrast=contrast, pivot=0.45, lift=0.02)
    g = g * (nl / np.maximum(l, 1e-4))[..., None]
    # split tone: warm highlights, neutral-cool shadows
    hi = np.clip((nl - 0.45) / 0.55, 0, 1)[..., None]
    lo = np.clip((0.35 - nl) / 0.35, 0, 1)[..., None]
    warm = np.array([1.06, 0.99, 0.86], np.float32) ** warmth
    cool = np.array([0.97, 1.0, 1.03], np.float32)
    g = g * (1 + (warm - 1) * hi) * (1 + (cool - 1) * lo)
    return np.clip(g, 0, 1)


def grade_steel(img):
    l = img @ LUMA
    g = l[..., None] + (np.clip(img, 0, 1) - l[..., None]) * 0.38
    nl = _curve(l, contrast=1.25, pivot=0.5, lift=0.03)
    g = g * (nl / np.maximum(l, 1e-4))[..., None]
    return np.clip(g * np.array([0.92, 0.99, 1.07], np.float32), 0, 1)


# ---------------------------------------------------------------- effects
def invert(img):
    return 1.0 - img


def bloom(img, amount):
    """Overexposed flash: lift toward white with a soft glow."""
    if amount <= 0:
        return img
    glow = cv2.GaussianBlur(img, (0, 0), img.shape[1] / 60)
    out = img + glow * amount * 1.5 + amount * 0.6
    return np.clip(out, 0, 1)


def dir_blur(img, angle_deg, length):
    length = int(max(1, length))
    if length < 3:
        return img
    k = np.zeros((length, length), np.float32)
    c = length // 2
    dx, dy = np.cos(np.radians(angle_deg)), np.sin(np.radians(angle_deg))
    for i in range(length):
        t = i - c
        x, y = int(round(c + t * dx)), int(round(c + t * dy))
        if 0 <= x < length and 0 <= y < length:
            k[y, x] = 1
    k /= k.sum()
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT)


def zoom_blur(img, strength, cx=0.5, cy=0.5, n=10):
    if strength <= 0.002:
        return img
    h, w = img.shape[:2]
    acc = np.zeros_like(img)
    for i in range(n):
        s = 1 + strength * i / (n - 1)
        M = cv2.getRotationMatrix2D((cx * w, cy * h), 0, s)
        acc += cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n


def grain(img, amount, seed, scale=1.0):
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    gh, gw = max(2, int(h / (1.6 * scale))), max(2, int(w / (1.6 * scale)))
    n = rng.standard_normal((gh, gw)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR)
    l = img @ LUMA
    weight = (0.35 + 0.65 * np.sin(np.clip(l, 0, 1) * np.pi))[..., None]  # strongest in mids
    return np.clip(img + n[..., None] * amount * weight, 0, 1)


def halftone(img, cell, angle=45):
    """Luma halftone: black dots on paper-white, rotated screen."""
    h, w = img.shape[:2]
    l = img @ LUMA
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.radians(angle)
    u = (xx * np.cos(a) + yy * np.sin(a)) / cell
    v = (-xx * np.sin(a) + yy * np.cos(a)) / cell
    du, dv = u - np.round(u), v - np.round(v)
    d = np.sqrt(du ** 2 + dv ** 2)
    lb = cv2.blur(l, (max(1, int(cell)), max(1, int(cell))))
    radius = np.sqrt(np.clip(1 - lb, 0, 1)) * 0.62
    aa = 1.5 / cell
    dot = np.clip((radius - d) / aa + 0.5, 0, 1)
    paper = np.array([0.93, 0.92, 0.89], np.float32)
    ink = np.array([0.06, 0.06, 0.07], np.float32)
    return paper * (1 - dot[..., None]) + ink * dot[..., None]


def film_burn(img, amount, seed=0):
    """Warm organic burn eating in from the right edge."""
    if amount <= 0:
        return img
    h, w = img.shape[:2]
    rng = np.random.default_rng(seed)
    n = cv2.resize(rng.random((8, 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    field = np.clip((xx - (1 - amount * 1.4)) * 3 + (n - 0.5) * 0.8, 0, 1)
    burn = np.stack([field ** 0.6, field ** 1.3 * 0.75, field ** 3 * 0.35], axis=2)
    out = 1 - (1 - img) * (1 - burn)
    return np.clip(out + (field ** 4)[..., None] * 0.8, 0, 1)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def ease_out(t, p=3):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** p


def ease_in(t, p=3):
    t = min(max(t, 0.0), 1.0)
    return t ** p
