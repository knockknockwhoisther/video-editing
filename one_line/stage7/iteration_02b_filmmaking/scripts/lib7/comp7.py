"""Stage 7 compositing layer on top of the ONE LINE engine (ol.py is not modified).

- render_rgba / render_over: the engine's painter renderer, but onto a transparent canvas or over a base image,
  so passes can be composited (reflections, depth layers, glows).
- mirror_items: the same scene mirrored through the floor (y = 0) -> a planar reflection pass.
- glass_floor: reflection pass + blur + falloff, as the base under the main pass (black worlds' material).
- PaperFloor: a tiling, mip-mapped paper-fibre texture on a plane (the paper worlds' material), fogs like the rest.
- spring(): damped-spring progress with overshoot/settle, per-object stiffness (distinct motion characters).
- trim(): a sub-path by arc-length fraction (stroke-on of glyph outlines, leader lines).
"""
import copy, functools, math
import numpy as np, cv2, skia
import ol
from ol import Renderer, PlanePath, PlaneImage, Ribbon, Extruded, Plane, Custom, Screen, visible_clip, fog_k, fog_filter

M = np.array([1.0, -1.0, 1.0])


# ------------------------------------------------------------------ passes
def _renderer(cam, fog, transparent=True, bg=(0, 0, 0)):
    r = Renderer(cam, bg, fog)
    if transparent:
        r.canvas.clear(skia.Color4f(0, 0, 0, 0))
    return r


def render_rgba(cam, items, fog=None):
    """Premultiplied RGBA float (H, W, 4)."""
    r = _renderer(cam, fog, True)
    items = [it for it in items if it is not None]
    items.sort(key=lambda it: -it.depth(cam))
    for it in items:
        it.draw(r)
    return r.buf.astype(np.float32) / 255.0


def render_over(cam, items, base_rgb, fog=None):
    """The engine's render, but drawn over an existing RGB image instead of a flat colour."""
    r = _renderer(cam, fog, False)
    b = (np.clip(base_rgb, 0, 1) * 255 + 0.5).astype(np.uint8)
    rgba = np.dstack([b, np.full(b.shape[:2], 255, np.uint8)])
    r.canvas.drawImage(skia.Image.fromarray(rgba, colorType=skia.ColorType.kRGBA_8888_ColorType), 0, 0)
    items = [it for it in items if it is not None]
    items.sort(key=lambda it: -it.depth(cam))
    for it in items:
        it.draw(r)
    return r.image()


def over(top_rgba, base_rgb):
    a = top_rgba[..., 3:4]
    return top_rgba[..., :3] + base_rgb * (1 - a)


# ------------------------------------------------------------------ mirror through the floor
def mplane(p):
    return Plane(p.O * M, p.ex * M, p.ey * M)


def on_floor(it, eps=2.0):
    if isinstance(it, (PlanePath, PlaneImage)):
        p = it.plane
        return abs(p.O[1]) < eps and abs(p.ex[1]) < 1e-6 and abs(p.ey[1]) < 1e-6
    if isinstance(it, Ribbon):
        return len(it.pts) == 0 or float(np.abs(it.pts[:, 1]).max()) < eps
    return False


def mirror_items(items):
    out = []
    for it in items:
        if it is None or on_floor(it) or isinstance(it, (Custom, Screen)):
            continue
        m = copy.copy(it)
        if isinstance(it, (PlanePath, PlaneImage)):
            m.plane = mplane(it.plane)
        elif isinstance(it, Extruded):
            m.plane = mplane(it.plane)
            m.d = -it.d                      # mirrored normal points the other way
        elif isinstance(it, Ribbon):
            m.pts = it.pts * M
            if it.normals is not None:
                m.normals = np.asarray(it.normals, float) * M
        else:
            continue
        out.append(m)
    return out


def glass_floor(cam, items, fog, strength=0.26, blur_design=5.0, bg=(0.0, 0.0, 0.0)):
    """Base image for a black-glass floor: the mirrored scene, softened, fading with screen depth below the
    horizon (stronger near the horizon = grazing angle)."""
    refl = render_rgba(cam, mirror_items(items), fog)
    s = cx_scale()
    k = max(1, int(blur_design * s * 3) | 1)
    rgb = cv2.GaussianBlur(refl[..., :3], (k, k), blur_design * s)
    h = rgb.shape[0]
    # horizon row of the floor plane for this camera (where y = 0 recedes to infinity)
    far = cam.pos + cam.fwd * 1e6 * np.array([1, 0, 1])
    try:
        hy = float(cam.proj(far)[1])
    except Exception:
        hy = h * 0.4
    y = np.arange(h, dtype=np.float32)[:, None]
    fall = np.clip(1.0 - (y - hy) / (h * 0.9), 0.35, 1.0)
    return np.asarray(bg, np.float32) + rgb * strength * fall[..., None]


@functools.lru_cache(maxsize=1)
def cx_scale():
    import cx
    return float(cx.S)


# ------------------------------------------------------------------ paper material
@functools.lru_cache(maxsize=2)
def paper_tile(n=1024, seed=7):
    """Tileable paper: low-frequency mottling + directional fibres + fine tooth. RGB uint8 around ol.PAPER."""
    rng = np.random.default_rng(seed)

    def band(sig_x, sig_y, amp):
        f = np.fft.fft2(rng.standard_normal((n, n)))
        ky = np.fft.fftfreq(n)[:, None]; kx = np.fft.fftfreq(n)[None, :]
        g = np.exp(-0.5 * ((kx * sig_x) ** 2 + (ky * sig_y) ** 2) * (2 * math.pi) ** 2)
        x = np.real(np.fft.ifft2(f * g))
        return x / (x.std() + 1e-9) * amp

    mott = band(90, 90, 0.011)
    fib = band(2.2, 18, 0.0065) + band(18, 2.5, 0.003)         # fibres mostly along one direction
    tooth = band(0.9, 0.9, 0.0055)
    v = 1.0 + mott + fib + tooth
    base = np.array(ol.PAPER, np.float32)
    img = np.clip(base[None, None, :] * v[..., None], 0, 1)
    return (img * 255 + 0.5).astype(np.uint8)


class PaperFloor(PlaneImage):
    """A repeating texture over a large rect of a plane (mip-mapped: no shimmer at grazing angles)."""

    def __init__(self, plane, rect, tile_units=900.0, img=None, order=1e7, fog=True, alpha=1.0):
        t = paper_tile() if img is None else img
        super().__init__(plane, t, rect, order=order, fog=fog, alpha=alpha)
        self.tile_units = tile_units
        self.anchor = (rect[0] + rect[2] / 2, rect[1] + rect[3] / 2)

    def depth(self, cam):
        return 1e9                               # always first: it is the ground

    def draw(self, r):
        cam = r.cam
        need, vis = visible_clip(self.plane, cam, self.rect)
        if need and vis is None:
            return
        x, y, w, h = self.rect
        img = _sk_tile(id(self.img), self.img)
        s = self.tile_units / img.width()
        m = skia.Matrix.Scale(s, s)
        smp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
        paint = skia.Paint(AntiAlias=True)
        paint.setShader(img.makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, smp, m))
        if self.alpha < 1:
            paint.setAlphaf(float(self.alpha))
        path = skia.Path(); path.addRect(skia.Rect.MakeXYWH(x, y, w, h))
        if need:
            path = skia.Op(path, vis, skia.PathOp.kIntersect_PathOp) or skia.Path()
        c = r.canvas
        c.save(); c.concat(self.plane.matrix(cam)); c.drawPath(path, paint); c.restore()


_TILES = {}


def _sk_tile(key, arr):
    if key not in _TILES:
        rgba = np.dstack([arr, np.full(arr.shape[:2], 255, np.uint8)])
        _TILES[key] = skia.Image.fromarray(rgba, colorType=skia.ColorType.kRGBA_8888_ColorType).withDefaultMipmaps()
    return _TILES[key]


# ------------------------------------------------------------------ motion
def spring(t, t0, freq=2.2, zeta=0.42, delay=0.0):
    """Progress 0 -> 1 of a damped spring released at t0 (+delay): overshoots and settles.
    freq in Hz (stiffness), zeta damping ratio (<1 overshoots)."""
    u = t - t0 - delay
    if u <= 0:
        return 0.0
    w = 2 * math.pi * freq
    wd = w * math.sqrt(1 - zeta * zeta)
    return float(1 - math.exp(-zeta * w * u) * (math.cos(wd * u) + zeta * w / wd * math.sin(wd * u)))


def back_out(u, s=1.6):
    u = min(max(u, 0.0), 1.0) - 1
    return u * u * ((s + 1) * u + s) + 1


# ------------------------------------------------------------------ paths
def trim(path, u0, u1):
    """Sub-path between arc-length fractions u0..u1 over all contours (contours run in order)."""
    if u1 <= 0 or u1 <= u0:
        return skia.Path()
    meas = skia.PathMeasure(path, False)
    lens = []
    while True:
        lens.append(meas.getLength())
        if not meas.nextContour():
            break
    total = sum(lens)
    a, b = u0 * total, u1 * total
    out = skia.Path()
    meas = skia.PathMeasure(path, False)
    acc = 0.0
    for L in lens:
        s0, s1 = max(a - acc, 0.0), min(b - acc, L)
        if s1 > s0:
            piece = skia.Path()
            meas.getSegment(s0, s1, piece, True)        # (getSegment into a shared path keeps only the last piece)
            out.addPath(piece)
        acc += L
        if not meas.nextContour():
            break
    return out
