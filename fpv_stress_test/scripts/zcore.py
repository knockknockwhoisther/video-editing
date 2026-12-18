"""ZINDAGI core library: source access, re-timing, grade, finishing, notation drawing,
typography, compositing and a resumable parallel frame writer.

Resolution independent: set env ZSCALE=1.0 for 3840x2160 (final) or 0.5 for 1920x1080 (prototypes).
All images are float32 RGB in 0..1 unless noted.
"""
import os, functools, math, subprocess, time, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24000 / 1001
SCALE = float(os.environ.get('ZSCALE', '0.5'))
W, H = int(round(3840 * SCALE)), int(round(2160 * SCALE))
SRC_DIR = os.path.join(ROOT, 'cache', 'src4k' if SCALE > 0.5 else 'src1k')
FONTS = os.path.join(ROOT, 'assets', 'fonts')
SONG = os.path.join(ROOT, 'source', 'music', 'Zindagi Meri Dance Dance (From _Daddy_)_spotdown.org.mp3')
SRC_VIDEO = os.path.join(ROOT, 'source', 'footage', 'Redbull f1 takes Miami - Johnny FPV.mp4')

# ---- music clock -------------------------------------------------------------------------
SONG_OFFSET = 177.20            # film t = song t - SONG_OFFSET
BEAT = 0.56611                  # measured local beat period (s)
DROP = 186.816 - SONG_OFFSET    # 9.616 film s
STABS = [s - SONG_OFFSET for s in (178.33, 178.99, 179.46, 180.06, 180.60, 181.17, 181.73)]
COUNTS = [s - SONG_OFFSET for s in (182.43, 183.52, 184.64, 185.74)]
def beat(n):   return DROP + n * BEAT          # beat n after the drop (film s)
def phrase(k): return DROP + 8 * k * BEAT     # phrase boundaries
MUSIC_END = phrase(7)                         # 41.32 film s (song 218.52)
def fr(t):  return int(round(t * FPS))        # film seconds -> film frame
def tt(n):  return n / FPS

# ---- palette -----------------------------------------------------------------------------
PAPER = np.array([236, 230, 218], np.float32) / 255
INK = np.array([20, 22, 30], np.float32) / 255
VERM = np.array([224, 69, 43], np.float32) / 255

def px(v):  # design units are defined at 3840 wide
    return v * SCALE

# ---- source access -----------------------------------------------------------------------
@functools.lru_cache(maxsize=48 if SCALE <= 0.5 else 12)
def _load(i):
    i = int(min(max(i, 0), 1279))
    im = cv2.imread(os.path.join(SRC_DIR, f'f{i:05d}.jpg'), cv2.IMREAD_COLOR)
    if im.shape[1] != W:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255

def src(i):
    return _load(int(i)).copy()

_dis = None
def _flow(a, b):
    global _dis
    if _dis is None:
        _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    s = 4 if SCALE > 0.5 else 2
    ga = cv2.cvtColor((a[::s, ::s] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    gb = cv2.cvtColor((b[::s, ::s] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    f = _dis.calc(ga, gb, None)
    return cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR) * s

def interp(fi):
    """Optical-flow interpolated source frame at fractional index fi (for slow motion)."""
    i0 = math.floor(fi); a = fi - i0
    if a < 0.02: return src(i0)
    if a > 0.98: return src(i0 + 1)
    A, B = _load(i0), _load(i0 + 1)
    f = _flow(A, B); g = _flow(B, A)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wa = cv2.remap(A, xx - f[..., 0] * a, yy - f[..., 1] * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(B, xx - g[..., 0] * (1 - a), yy - g[..., 1] * (1 - a), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return wa * (1 - a) + wb * a

def retimed(fi, speed):
    """Source frame at fractional index fi, playing at `speed` source-frames per film frame.
    speed > 1.25: shutter-accumulated motion blur over the covered frames (180-degree shutter).
    speed < 0.9 : optical-flow interpolation. Otherwise nearest frame."""
    if speed > 1.25:
        span = speed * 0.5
        idx = np.unique(np.clip(np.round(np.linspace(fi - span / 2, fi + span / 2, max(2, int(round(span)) + 1))), 0, 1279).astype(int))
        acc = np.zeros((H, W, 3), np.float32)
        for k in idx: acc += _load(k)
        return acc / len(idx)
    if speed < 0.9:
        return interp(fi)
    return src(round(fi))

# ---- time-remap curves -------------------------------------------------------------------
def ease(x):  # smootherstep
    x = min(max(x, 0.0), 1.0); return x * x * x * (x * (x * 6 - 15) + 10)

class Ramp:
    """Piecewise speed curve -> source position by integration (frame-accurate, deterministic).
    keys: list of (film_frame_offset, speed); speed is interpolated smoothly between keys."""
    def __init__(self, f0, keys, length):
        self.f0 = f0; sp = []
        for n in range(length + 1):
            for (a, va), (b, vb) in zip(keys, keys[1:]):
                if a <= n <= b:
                    sp.append(va + (vb - va) * ease((n - a) / max(1e-6, b - a))); break
            else:
                sp.append(keys[-1][1] if n > keys[-1][0] else keys[0][1])
        self.speed = np.array(sp); self.pos = f0 + np.concatenate([[0], np.cumsum(self.speed[:-1])])
    def at(self, n):
        n = int(min(max(n, 0), len(self.pos) - 1)); return float(self.pos[n]), float(self.speed[n])

# ---- grade -------------------------------------------------------------------------------
def _lut():
    x = np.linspace(0, 1, 1024, dtype=np.float32)
    # contrast around a mid pivot then soft filmic shoulder and toe
    c = np.clip((x - 0.40) * 1.24 + 0.40, 0, None)
    sh = np.where(c > 0.62, 0.62 + (1 - np.exp(-(c - 0.62) / 0.36)) * 0.36, c)
    toe = sh ** 1.06
    out = []
    for blk, wht in ((0.022, 0.975), (0.026, 0.950), (0.040, 0.895)):   # ink blacks, paper whites
        out.append(blk + toe / toe.max() * (wht - blk))
    return np.stack(out, 1)
LUT = _lut()

def grade(img, sat=0.86, warmth=0.0, exposure=0.0):
    x = np.clip(img * (2 ** exposure), 0, 1)
    hsv = cv2.cvtColor(x, cv2.COLOR_RGB2HSV)   # H 0..360
    h, s = hsv[..., 0], hsv[..., 1]
    def band(c, w):  # soft hue window
        d = np.abs(((h - c + 180) % 360) - 180); return np.clip(1 - d / w, 0, 1) ** 1.5
    g = band(100, 50); cy = band(172, 22); b = band(210, 30); r = np.maximum(band(8, 26), band(38, 18))
    s *= sat * (1 - 0.62 * g) * (1 - 0.55 * cy) * (1 - 0.18 * b) * (1 + 0.22 * r)
    h += g * (58 - h) * 0.45 * (h > 58) + cy * (200 - h) * 0.7 + b * (212 - h) * 0.3
    hsv[..., 0] = h % 360; hsv[..., 1] = np.clip(s, 0, 1)
    x = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    if warmth: x = x * (1 + np.array([0.04, 0.01, -0.04], np.float32) * warmth)
    idx = np.clip(x * 1023, 0, 1023).astype(np.int32)
    return np.stack([LUT[idx[..., c], c] for c in range(3)], -1)

# ---- finishing (halation, vignette, grain) ----------------------------------------------
_vig = None
def _vignette():
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
        _vig = (1 - 0.20 * r ** 2.4)[..., None].astype(np.float32)
    return _vig

def finish(img, n, grain=0.011, halation=0.10, vignette=True):
    x = img
    if halation:
        y = x @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        m = np.clip((y - 0.78) / 0.2, 0, 1)
        sm = cv2.resize(m, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), W / 8 * 0.012)
        hb = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        x = x + hb * np.array([1.0, 0.42, 0.22], np.float32) * halation
    if vignette: x = x * _vignette()
    if grain:
        rng = np.random.default_rng(n * 7919 + 13)
        gs = max(1, int(round(2 * SCALE)))
        g = rng.standard_normal((H // gs + 1, W // gs + 1)).astype(np.float32)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) if gs > 1 else g[:H, :W]
        y = np.clip(x.mean(2, keepdims=True), 0, 1)
        x = x + g[..., None] * grain * (0.35 + 1.3 * y * (1 - y))
    return np.clip(x, 0, 1)

# ---- compositing ------------------------------------------------------------------------
def over(dst, rgba):
    a = rgba[..., 3:4]; return dst * (1 - a) + rgba[..., :3] * a

def solid(col):
    return np.broadcast_to(np.asarray(col, np.float32), (H, W, 3)).copy()

def affine(img, scale=1.0, rot=0.0, cx=None, cy=None, dx=0.0, dy=0.0, border=cv2.BORDER_REFLECT):
    cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    M = cv2.getRotationMatrix2D((cx, cy), rot, scale); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)

def rect_mask(x0, y0, x1, y1, feather=1.0):
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, -1)
    if feather > 0: m = cv2.GaussianBlur(m, (0, 0), feather)
    return m[..., None]

# ---- drawing: notation layer (RGBA, supersampled lines) ---------------------------------
class Layer:
    def __init__(self):
        self.rgba = np.zeros((H, W, 4), np.float32)
    def _stamp(self, mask, col, alpha=1.0):
        a = mask[..., None] * alpha
        self.rgba[..., :3] = self.rgba[..., :3] * (1 - a) + np.asarray(col, np.float32) * a
        self.rgba[..., 3:4] = self.rgba[..., 3:4] * (1 - a) + a
    def polyline(self, pts, col=VERM, width=3.0, alpha=1.0, dash=None):
        if len(pts) < 2: return
        m = np.zeros((H, W), np.float32); sh = 4
        P = np.round(np.asarray(pts, np.float64) * (1 << sh)).astype(np.int32)
        wpx = max(1, int(round(px(width))))
        if dash:
            seg = dash_split(np.asarray(pts, np.float64), px(dash[0]), px(dash[1]))
            for s in seg:
                Q = np.round(s * (1 << sh)).astype(np.int32)
                cv2.polylines(m, [Q], False, 1.0, wpx, cv2.LINE_AA, sh)
        else:
            cv2.polylines(m, [P], False, 1.0, wpx, cv2.LINE_AA, sh)
        self._stamp(m, col, alpha)
    def circle(self, c, r, col=VERM, width=3.0, alpha=1.0, fill=False):
        m = np.zeros((H, W), np.float32); sh = 4
        cv2.circle(m, (int(c[0] * 16), int(c[1] * 16)), int(r * 16), 1.0, -1 if fill else max(1, int(round(px(width)))), cv2.LINE_AA, sh)
        self._stamp(m, col, alpha)
    def cross(self, c, size=22, col=VERM, width=3.0, alpha=1.0):
        s = px(size)
        self.polyline([(c[0] - s, c[1]), (c[0] + s, c[1])], col, width, alpha)
        self.polyline([(c[0], c[1] - s), (c[0], c[1] + s)], col, width, alpha)
    def arrow(self, p, d, size=26, col=VERM, width=3.0, alpha=1.0):
        d = np.asarray(d, float); d /= (np.linalg.norm(d) + 1e-9); nrm = np.array([-d[1], d[0]]); s = px(size)
        a = np.asarray(p) - d * s + nrm * s * 0.55; b = np.asarray(p) - d * s - nrm * s * 0.55
        self.polyline([a, p, b], col, width, alpha)
    def text(self, txt, pos, size=40, font='DMMono-Regular.ttf', col=INK, alpha=1.0, anchor='la', tracking=0):
        im = text_rgba(txt, size, font, tuple(np.asarray(col)), tracking)
        if np.mean(col) > 0.5 and size < 120 and alpha > 0:   # light type on footage: soft ink shadow for legibility
            sh = shadow_rgba(txt, size, font, tracking)
            place(self.rgba, sh, (pos[0], pos[1] + px(3)), anchor, alpha * 0.55)
        place(self.rgba, im, pos, anchor, alpha)

def dash_split(P, on, off):
    seg_len = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg_len)])
    out = []; d = 0.0; L = cum[-1]
    while d < L:
        e = min(d + on, L); ts = np.linspace(d, e, max(2, int((e - d) / 2) + 2))
        out.append(np.stack([np.interp(ts, cum, P[:, 0]), np.interp(ts, cum, P[:, 1])], 1)); d = e + off
    return out

def partial(P, frac):
    """First `frac` (0..1) of a polyline by arc length (for draw-on animation)."""
    P = np.asarray(P, float)
    if frac >= 1: return P
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1] * max(frac, 0)
    k = np.searchsorted(cum, L)
    if k <= 0: return P[:1]
    a = (L - cum[k - 1]) / max(1e-9, seg[k - 1]); return np.vstack([P[:k], P[k - 1] + (P[k] - P[k - 1]) * a])

# ---- typography ---------------------------------------------------------------------------
@functools.lru_cache(maxsize=256)
def text_rgba(txt, size, font, col, tracking=0):
    f = ImageFont.truetype(os.path.join(FONTS, font), max(4, int(round(px(size)))))
    if tracking:
        widths = [f.getlength(ch) for ch in txt]; tw = sum(widths) + px(tracking) * (len(txt) - 1)
    else:
        tw = f.getlength(txt)
    asc, desc = f.getmetrics(); pad = int(px(size) * 0.5)
    im = Image.new('L', (int(tw) + 2 * pad, asc + desc + 2 * pad), 0); d = ImageDraw.Draw(im)
    if tracking:
        x = pad
        for ch, w_ in zip(txt, widths): d.text((x, pad), ch, font=f, fill=255); x += w_ + px(tracking)
    else:
        d.text((pad, pad), txt, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    rgba = np.zeros(a.shape + (4,), np.float32); rgba[..., :3] = np.asarray(col, np.float32); rgba[..., 3] = a
    return rgba, pad, asc

@functools.lru_cache(maxsize=256)
def shadow_rgba(txt, size, font, tracking=0):
    im, pad, asc = text_rgba(txt, size, font, tuple(INK), tracking)
    sh = im.copy(); sh[..., 3] = np.clip(cv2.GaussianBlur(im[..., 3], (0, 0), max(1.0, px(size) * 0.12)) * 1.6, 0, 1)
    return sh, pad, asc

def place(dst_rgba, t, pos, anchor='la', alpha=1.0):
    im, pad, asc = t; h, w = im.shape[:2]
    x, y = pos
    if anchor[0] == 'm': x -= w / 2
    elif anchor[0] == 'r': x -= w - pad
    else: x -= pad
    if anchor[1] == 's': y -= pad + asc          # baseline
    elif anchor[1] == 'm': y -= h / 2
    else: y -= pad
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    s = im[y0 - y:y1 - y, x0 - x:x1 - x].copy(); s[..., 3] *= alpha
    a = s[..., 3:4]; d = dst_rgba[y0:y1, x0:x1]
    if d.shape[2] == 4:
        d[..., :3] = d[..., :3] * (1 - a) + s[..., :3] * a; d[..., 3:4] = d[..., 3:4] * (1 - a) + a
    else:
        d[...] = d * (1 - a) + s[..., :3] * a

# ---- writer -----------------------------------------------------------------------------
def to8(img):
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)

def render_range(name, frames, fn, workers=4):
    """Render film frames with fn(n)->float RGB; resumable (skips existing PNGs); parallel via fork."""
    out = os.path.join(ROOT, 'build', name, 'frames'); os.makedirs(out, exist_ok=True)
    todo = [n for n in frames if not os.path.exists(os.path.join(out, f'{n:05d}.png'))]
    t0 = time.time()
    def work(chunk):
        for n in chunk:
            im = fn(n); p = os.path.join(out, f'{n:05d}.png')
            cv2.imwrite(p + '.tmp.png', cv2.cvtColor(to8(im), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
            os.replace(p + '.tmp.png', p)
    pids = []
    for k in range(workers):
        chunk = todo[k::workers]
        if not chunk: continue
        pid = os.fork()
        if pid == 0:
            try: work(chunk)
            finally: os._exit(0)
        pids.append(pid)
    for p in pids: os.waitpid(p, 0)
    dt = time.time() - t0
    log = os.path.join(ROOT, 'build', name, 'render_times.jsonl')
    with open(log, 'a') as fh: fh.write(json.dumps(dict(name=name, frames=len(todo), seconds=round(dt, 1), scale=SCALE, w=W, h=H, workers=workers)) + '\n')
    print(f'[{name}] rendered {len(todo)} frames in {dt:.1f}s ({dt / max(1, len(todo)):.2f}s/frame wall)')
    return out

def encode(name, first, count, out_mp4, audio=None, crf=16, extra_audio_args=()):
    d = os.path.join(ROOT, 'build', name, 'frames')
    cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', '24000/1001', '-start_number', str(first), '-i', os.path.join(d, '%05d.png')]
    if audio: cmd += ['-i', audio]
    cmd += ['-frames:v', str(count), '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p',
            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart']
    if audio: cmd += ['-c:a', 'aac', '-b:a', '256k', '-shortest', *extra_audio_args]
    cmd += [out_mp4]
    subprocess.run(cmd, check=True); return out_mp4
