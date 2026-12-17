"""ONE LINE — a small 3D compositor built on Skia perspective matrices.

World: x right, y DOWN, z forward (into the screen), in design units (the 1080 x 1920 page = 1080 x 1920 units).
Everything planar (the paper page, footage, type, logo shards, the line painted on a surface) is drawn by
Skia with the plane's exact homography, so vector edges stay crisp under perspective and footage is
sampled with mipmaps.  Planes are clipped to the camera's near plane here (Skia does not do it for every
primitive).  Non-planar curves (the red line in free space) are projected ribbons.
Items are drawn back to front (painter's algorithm)."""
import os, sys, math, functools
import numpy as np, cv2, skia

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "concepts", "_lib"))
import cx  # noqa: E402
from cx import P, Vec, smoothstep, ease_out, ease_in  # noqa: E402,F401

OW, OH, S = cx.OW, cx.OH, cx.S
PAPER = cx.hexc("#EEECE6")
PAPER_D = cx.hexc("#E4E1D9")
INK = cx.hexc("#141414")
BLACK = cx.hexc("#0B0B0B")
RED = cx.RED
RULE = cx.hexc("#CFCBC1")
GREY = cx.hexc("#8A8780")

ARCHIVO = "Archivo-VF.ttf"
PLEX = cx.PLEX
SERIF_I = cx.SERIF_I
BEAT = cx.BEAT
SONG_DROP = cx.SONG_DROP


# ------------------------------------------------------------------ easing / keys
def clamp01(u):
    return float(min(1.0, max(0.0, u)))


def ease_io(u, p=3):
    u = clamp01(u)
    return 4 * u ** 3 if (p == 3 and u < 0.5) else (1 - (-2 * u + 2) ** 3 / 2 if p == 3 else u * u * (3 - 2 * u))


def ease_expo_io(u):
    u = clamp01(u)
    if u in (0.0, 1.0):
        return u
    return 2 ** (20 * u - 10) / 2 if u < 0.5 else (2 - 2 ** (-20 * u + 10)) / 2


def ease_expo_out(u):
    u = clamp01(u)
    return 1.0 if u == 1 else 1 - 2 ** (-10 * u)


def ease_expo_in(u):
    u = clamp01(u)
    return 0.0 if u == 0 else 2 ** (10 * u - 10)


def seg(t, t0, t1, ease=ease_io):
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def lerp(a, b, u):
    return np.asarray(a, np.float64) * (1 - u) + np.asarray(b, np.float64) * u


def keys(t, ks):
    """Piecewise keyframes [(t, value, ease_into_this_key), ...] -> value at t (vectors ok)."""
    if t <= ks[0][0]:
        return np.asarray(ks[0][1], np.float64)
    for (t0, v0, _), (t1, v1, e) in zip(ks[:-1], ks[1:]):
        if t <= t1:
            return lerp(v0, v1, (e or ease_io)((t - t0) / (t1 - t0)))
    return np.asarray(ks[-1][1], np.float64)


# ------------------------------------------------------------------ fonts
@functools.lru_cache(maxsize=1024)
def vface(name, wght=None, wdth=None):
    tf = skia.Typeface.MakeFromFile(os.path.join(cx.FONTS, name))
    C = skia.FontArguments.VariationPosition.Coordinate
    co = []
    if wght is not None:
        co.append(C(0x77676874, float(wght)))
    if wdth is not None:
        co.append(C(0x77647468, float(wdth)))
    if co:
        cc = skia.FontArguments.VariationPosition.Coordinates(co)
        pos = skia.FontArguments.VariationPosition(cc)
        args = skia.FontArguments(); args.setVariationDesignPosition(pos)
        tf = tf.makeClone(args)
        cx._KEEP.append((cc, pos, args))
    return tf


def vfont(name, size, wght=None, wdth=None):
    if wdth is not None:
        wdth = round(float(wdth) * 2) / 2
    if wght is not None:
        wght = round(float(wght))
    f = skia.Font(vface(name, wght, wdth), float(size))
    f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone)
    return f


@functools.lru_cache(maxsize=512)
def text_path(text, name, size, wght=None, wdth=None, tracking=0.0):
    """Outline of a string as one skia path in local units: baseline at y = 0, starting at x = 0.
    Returns (path, advance width, cap height, per-glyph x offsets)."""
    f = vfont(name, size, wght, wdth)
    gl = f.textToGlyphs(text)
    adv = f.getWidths(gl)
    path = skia.Path()
    xs, x = [], 0.0
    for g, a in zip(gl, adv):
        gp = f.getPath(g)
        if gp is not None:
            path.addPath(gp, x, 0.0)
        xs.append(x)
        x += a + tracking * size
    width = x - tracking * size
    m = f.getMetrics()
    cap = m.fCapHeight if m.fCapHeight > 0 else -m.fAscent * 0.72
    return path, width, cap, tuple(xs)


def glyph_paths(text, name, size, wght=None, wdth=None, tracking=0.0):
    """Per-glyph outline paths (each in the word's local coordinates) + widths."""
    f = vfont(name, size, wght, wdth)
    gl = f.textToGlyphs(text)
    adv = f.getWidths(gl)
    out, x = [], 0.0
    for ch, g, a in zip(text, gl, adv):
        gp = f.getPath(g) or skia.Path()
        p = skia.Path(); p.addPath(gp, x, 0.0)
        out.append((ch, p, x, a))
        x += a + tracking * size
    return out, x - tracking * size


# ------------------------------------------------------------------ camera
class Cam:
    """yaw: rotation about the vertical (0 = looking along +z, +90 = along +x); pitch: + looks down
    (90 = straight down, screen-up = the yaw direction); roll: + rotates the image clockwise.
    f: focal length in design px (1080-wide frame)."""

    def __init__(self, pos, yaw=0.0, pitch=0.0, roll=0.0, f=1000.0):
        self.pos = np.asarray(pos, np.float64)
        self.yaw, self.pitch, self.roll, self.f_design = yaw, pitch, roll, f
        y, p, r = np.radians([yaw, pitch, roll])
        fwd = np.array([math.cos(p) * math.sin(y), math.sin(p), math.cos(p) * math.cos(y)])
        right = np.array([math.cos(y), 0.0, -math.sin(y)])
        down = np.cross(fwd, right)
        cr, sr = math.cos(r), math.sin(r)
        right, down = right * cr - down * sr, right * sr + down * cr
        self.R = np.array([right, down, fwd])
        self.f = f * S
        self.K = np.array([[self.f, 0, OW / 2], [0, self.f, OH / 2], [0, 0, 1.0]])
        self.near = 2.0

    @staticmethod
    def look(pos, target, roll=0.0, f=1000.0):
        d = np.asarray(target, np.float64) - np.asarray(pos, np.float64)
        yaw = math.degrees(math.atan2(d[0], d[2]))
        pitch = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
        return Cam(pos, yaw, pitch, roll, f)

    def to_cam(self, Pw):
        return (np.asarray(Pw, np.float64) - self.pos) @ self.R.T

    def proj_c(self, Pc):
        Pc = np.asarray(Pc, np.float64)
        z = np.maximum(Pc[..., 2], 1e-6)
        return np.stack([OW / 2 + self.f * Pc[..., 0] / z, OH / 2 + self.f * Pc[..., 1] / z], -1)

    def proj(self, Pw):
        return self.proj_c(self.to_cam(Pw))

    def depth(self, Pw):
        return float(self.to_cam(Pw)[..., 2].mean())

    @property
    def fwd(self):
        return self.R[2]


# ------------------------------------------------------------------ planes
class Plane:
    """point(x, y) = O + x * ex + y * ey  (ex, ey: world vectors per plane unit)."""

    def __init__(self, O, ex=(1, 0, 0), ey=(0, 1, 0)):
        self.O = np.asarray(O, np.float64); self.ex = np.asarray(ex, np.float64); self.ey = np.asarray(ey, np.float64)

    def point(self, x, y):
        return self.O + np.multiply.outer(np.asarray(x, np.float64), self.ex) + np.multiply.outer(np.asarray(y, np.float64), self.ey)

    @property
    def normal(self):
        n = np.cross(self.ex, self.ey)
        return n / (np.linalg.norm(n) + 1e-12)

    def offset(self, d):
        return Plane(self.O + self.normal * d, self.ex, self.ey)

    def H(self, cam):
        """3x3 homography plane (x, y, 1) -> screen px, with w = camera-space depth (not normalised)."""
        R = cam.R
        return cam.K @ np.column_stack([R @ self.ex, R @ self.ey, R @ (self.O - cam.pos)])

    def wrow(self, cam):
        return (cam.R @ np.column_stack([self.ex, self.ey, self.O - cam.pos]))[2]

    def matrix(self, cam):
        h = self.H(cam)
        return skia.Matrix.MakeAll(*[float(v) for v in h.flatten()])


# standard planes
def floor_plane(y=0.0):
    """Horizontal plane at height y; plane x = world x, plane y = -world z (so text on it reads with its top
    pointing along +z, i.e. upright for a camera looking along +z / looking down with yaw 0)."""
    return Plane((0, y, 0), (1, 0, 0), (0, 0, -1))


def wall_plane(z=0.0):
    """Vertical plane facing a camera that looks along +z (plane x = world x, plane y = world y)."""
    return Plane((0, 0, z), (1, 0, 0), (0, 1, 0))


def clip_poly2(pts, a, b, c, near):
    """Clip a 2D polygon (plane coords) to the half-plane a*x + b*y + c >= near."""
    out = []
    n = len(pts)
    if n == 0:
        return np.zeros((0, 2))
    w = pts[:, 0] * a + pts[:, 1] * b + c
    for i in range(n):
        j = (i + 1) % n
        ina, inb = w[i] >= near, w[j] >= near
        if ina:
            out.append(pts[i])
        if ina != inb:
            u = (near - w[i]) / (w[j] - w[i])
            out.append(pts[i] + (pts[j] - pts[i]) * u)
    return np.array(out)


def rect_poly(x, y, w, h):
    return np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], np.float64)


def path_poly(pts, close=True):
    p = skia.Path()
    if len(pts):
        p.moveTo(float(pts[0][0]), float(pts[0][1]))
        for q in pts[1:]:
            p.lineTo(float(q[0]), float(q[1]))
        if close:
            p.close()
    return p


def visible_clip(plane, cam, bounds):
    """(needs_clip, clip path in plane coords or None if fully invisible). bounds = (x, y, w, h)."""
    a, b, c = plane.wrow(cam)
    corners = rect_poly(*bounds)
    w = corners @ np.array([a, b]) + c
    near = cam.near
    if (w >= near).all():
        return False, None
    if (w < near).all():
        return True, None
    poly = clip_poly2(corners, a, b, c, near)
    if len(poly) < 3:
        return True, None
    return True, path_poly(poly)


# ------------------------------------------------------------------ paints
def col4(c, a=1.0):
    c = np.clip(np.asarray(c, np.float32), 0, 1)
    return skia.Color4f(float(c[0]), float(c[1]), float(c[2]), float(a))


def fill(c, a=1.0, blur=0.0):
    p = skia.Paint(AntiAlias=True, Color4f=col4(c, a))
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(blur)))
    return p


def stroke(c, w, a=1.0, cap="butt", join="miter"):
    p = fill(c, a)
    p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(float(w))
    p.setStrokeCap({"butt": skia.Paint.kButt_Cap, "round": skia.Paint.kRound_Cap, "square": skia.Paint.kSquare_Cap}[cap])
    p.setStrokeJoin({"miter": skia.Paint.kMiter_Join, "round": skia.Paint.kRound_Join, "bevel": skia.Paint.kBevel_Join}[join])
    p.setStrokeMiter(8)
    return p


def fog_k(depth, fog):
    """fog = (colour, distance at which ~63% fogged, start)."""
    if fog is None:
        return 0.0
    col, dist, start = fog
    return 1.0 - math.exp(-max(0.0, depth - start) / dist)


def fog_col(c, depth, fog):
    k = fog_k(depth, fog)
    return np.asarray(c, np.float32) if k <= 0 else np.asarray(c, np.float32) * (1 - k) + np.asarray(fog[0], np.float32) * k


def fog_filter(k, col):
    m = [1 - k, 0, 0, 0, col[0] * k, 0, 1 - k, 0, 0, col[1] * k, 0, 0, 1 - k, 0, col[2] * k, 0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix([float(v) for v in m])


SAMPLE_LIN = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
SAMPLE_CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())


_SKMEMO = {}


def to_skimage(img, mip=False):
    """numpy RGB(A) (u8 or float 0..1) -> skia.Image.  Read-only inputs (memoised graded footage) are converted once."""
    if isinstance(img, np.ndarray) and not img.flags.writeable:
        k = (id(img), mip)
        e = _SKMEMO.get(k)
        if e is not None and e[0] is img:
            return e[1]
        si = _to_skimage(img)
        if mip:
            si = si.withDefaultMipmaps()
        _SKMEMO[k] = (img, si)
        if len(_SKMEMO) > 160:
            _SKMEMO.pop(next(iter(_SKMEMO)))
        return si
    si = _to_skimage(img)
    return si.withDefaultMipmaps() if mip else si


def _to_skimage(img):
    if img.dtype != np.uint8:
        img = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    if img.shape[2] == 3:
        img = cv2.cvtColor(img, cv2.COLOR_RGB2RGBA)
    return skia.Image.fromarray(np.ascontiguousarray(img), skia.ColorType.kRGBA_8888_ColorType,
                                skia.AlphaType.kUnpremul_AlphaType)


# ------------------------------------------------------------------ scene items
class Item:
    order = 0.0   # tie-breaker added to depth (negative = drawn later / on top)

    def depth(self, cam):
        return 0.0

    def draw(self, r):
        pass


class PlanePath(Item):
    """A vector path on a plane (fill or stroke), crisp under perspective, near-clipped."""

    def __init__(self, plane, path, paint, bounds=None, anchor=None, order=0.0, fog=True):
        self.plane, self.path, self.paint = plane, path, paint
        b = path.computeTightBounds() if bounds is None else None
        self.bounds = bounds if bounds is not None else (b.left(), b.top(), b.width(), b.height())
        if paint.getStyle() != skia.Paint.kFill_Style:
            sw = paint.getStrokeWidth()
            x, y, w, h = self.bounds
            self.bounds = (x - sw, y - sw, w + 2 * sw, h + 2 * sw)
        x, y, w, h = self.bounds
        self.anchor = anchor if anchor is not None else (x + w / 2, y + h / 2)
        self.order, self.use_fog = order, fog

    def depth(self, cam):
        return cam.depth(self.plane.point(*self.anchor)) + self.order

    def draw(self, r):
        cam = r.cam
        need, clip = visible_clip(self.plane, cam, self.bounds)
        if need and clip is None:
            return
        path = self.path
        paint = self.paint
        if need:
            if paint.getStyle() != skia.Paint.kFill_Style:
                fp = skia.Path()
                paint.getFillPath(path, fp)
                path = fp
                paint = skia.Paint(paint); paint.setStyle(skia.Paint.kFill_Style)
            path = skia.Op(path, clip, skia.PathOp.kIntersect_PathOp) or skia.Path()
        if self.use_fog and r.fog is not None:
            k = fog_k(max(self.depth(cam) - self.order, 0), r.fog)
            if k > 0.001:
                paint = skia.Paint(paint); paint.setColorFilter(fog_filter(k, r.fog[0]))
        c = r.canvas
        c.save(); c.concat(self.plane.matrix(cam)); c.drawPath(path, paint); c.restore()


class PlaneImage(Item):
    """A footage frame (or any image) mapped onto rect (x, y, w, h) of a plane, optionally clipped by a path
    (plane coords, e.g. a glyph, a shard, a visor hole).  Fog / tint via colour filter."""

    def __init__(self, plane, img, rect, clip=None, alpha=1.0, order=0.0, fog=True, color_filter=None, cubic=None):
        self.plane, self.img, self.rect, self.clip = plane, img, rect, clip
        self.alpha, self.order, self.use_fog, self.cf, self.cubic = alpha, order, fog, color_filter, cubic
        x, y, w, h = rect
        self.anchor = (x + w / 2, y + h / 2)

    def depth(self, cam):
        return cam.depth(self.plane.point(*self.anchor)) + self.order

    def draw(self, r):
        cam = r.cam
        need, vis = visible_clip(self.plane, cam, self.rect)
        if need and vis is None:
            return
        x, y, w, h = self.rect
        img = self.img if isinstance(self.img, skia.Image) else to_skimage(self.img)
        m = skia.Matrix.Scale(w / img.width(), h / img.height()); m.postTranslate(x, y)
        # magnification estimate at the anchor: decide sampling
        mag = r.scale_at(self.plane, self.anchor) * w / img.width()
        smp = SAMPLE_CUBIC if (self.cubic if self.cubic is not None else mag > 1.15) else SAMPLE_LIN
        if smp is SAMPLE_LIN and img.width() > 640:
            # media registry (Phase 2): high-resolution footage drawn small or edge-on gets mipmaps, so it is
            # filtered instead of aliasing.  640-wide images keep the original path unchanged.
            img = to_skimage(self.img, mip=True) if isinstance(self.img, np.ndarray) else img.withDefaultMipmaps()
        paint = skia.Paint(AntiAlias=True)
        paint.setShader(img.makeShader(skia.TileMode.kDecal, skia.TileMode.kDecal, smp, m))
        if self.alpha < 1:
            paint.setAlphaf(float(self.alpha))
        cf = self.cf
        if self.use_fog and r.fog is not None:
            k = fog_k(max(self.depth(cam) - self.order, 0), r.fog)
            if k > 0.001:
                ff = fog_filter(k, r.fog[0])
                cf = ff if cf is None else skia.ColorFilters.Compose(ff, cf)
        if cf is not None:
            paint.setColorFilter(cf)
        path = skia.Path(); path.addRect(skia.Rect.MakeXYWH(x, y, w, h))
        if self.clip is not None:
            path = skia.Op(path, self.clip, skia.PathOp.kIntersect_PathOp) or skia.Path()
        if need:
            path = skia.Op(path, vis, skia.PathOp.kIntersect_PathOp) or skia.Path()
        c = r.canvas
        c.save(); c.concat(self.plane.matrix(cam)); c.drawPath(path, paint); c.restore()


class Ribbon(Item):
    """A 3D polyline drawn as a ribbon of constant world width.
    normals: None -> faces the camera; else (N,3) or (3,) surface normal (flat ribbon lying on a surface)."""

    def __init__(self, pts, width, color, normals=None, alpha=1.0, order=0.0, fog=True, chunk=None, blur=0.0):
        self.pts = np.asarray(pts, np.float64)
        self.blur = blur
        self.width, self.color, self.normals, self.alpha, self.order, self.use_fog = width, color, normals, alpha, order, fog

    def depth(self, cam):
        if len(self.pts) == 0:
            return -1e9
        return float(cam.to_cam(self.pts)[:, 2].mean()) + self.order

    def quads(self, cam):
        P_ = self.pts
        if len(P_) < 2:
            return []
        t = np.gradient(P_, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
        if self.normals is None:
            view = P_ - cam.pos
            b = np.cross(t, view)
        else:
            n = np.broadcast_to(np.asarray(self.normals, np.float64), P_.shape)
            b = np.cross(t, n)
        b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-12
        w = np.broadcast_to(np.asarray(self.width, np.float64), (len(P_),))[:, None] / 2
        L = cam.to_cam(P_ + b * w); Rr = cam.to_cam(P_ - b * w)
        return L, Rr

    def draw(self, r):
        cam = r.cam
        q = self.quads(cam)
        if not q:
            return
        L, Rr = q
        near = cam.near
        path = skia.Path(); path.setFillType(skia.PathFillType.kWinding)
        ok_all = (L[:, 2] > near) & (Rr[:, 2] > near)
        if ok_all.all():
            # single outline polygon: left side forward, right side back
            pl = cam.proj_c(L); pr = cam.proj_c(Rr)
            poly = np.vstack([pl, pr[::-1]])
            path = path_poly(poly)
            path.setFillType(skia.PathFillType.kWinding)
        else:
            for i in range(len(L) - 1):
                quad = np.array([L[i], L[i + 1], Rr[i + 1], Rr[i]])
                if (quad[:, 2] < near).all():
                    continue
                if (quad[:, 2] < near).any():
                    quad = clip3_near(quad, near)
                    if len(quad) < 3:
                        continue
                path.addPath(path_poly(cam.proj_c(quad)))
        col = self.color
        if self.use_fog and r.fog is not None:
            col = fog_col(col, max(self.depth(cam) - self.order, 0), r.fog)
        r.canvas.drawPath(path, fill(col, self.alpha, blur=self.blur * S))


def clip3_near(poly, near):
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        ina, inb = a[2] >= near, b[2] >= near
        if ina:
            out.append(a)
        if ina != inb:
            u = (near - a[2]) / (b[2] - a[2])
            out.append(a + (b - a) * u)
    return np.array(out)


class Custom(Item):
    """Arbitrary draw function fn(renderer) with a fixed world anchor for sorting."""

    def __init__(self, anchor, fn, order=0.0):
        self.anchor, self.fn, self.order = np.asarray(anchor, np.float64), fn, order

    def depth(self, cam):
        return cam.depth(self.anchor) + self.order

    def draw(self, r):
        self.fn(r)


class Screen(Item):
    """2D overlay drawn in screen space after everything (HUD, type locked to the frame)."""

    def __init__(self, fn, order=-1e9):
        self.fn, self.order = fn, order

    def depth(self, cam):
        return self.order

    def draw(self, r):
        self.fn(r)


# ------------------------------------------------------------------ extruded type
class Extruded(Item):
    """A path on a plane, extruded along the plane normal by `depth` (world units, toward -normal = away
    from a camera on the +normal side... sign given by depth).  Drawn as stacked slices back-to-front
    (count adapts to the projected extrusion length), then the front face.
    face: colour, or {"img", "rect", "cf"} to fill the face with footage; side: colour (shaded from dark at the back
    to light at the front)."""

    def __init__(self, plane, path, depth, face, side, back=None, order=0.0, edge=None, fog=True, slices=None):
        self.plane, self.path, self.d = plane, path, depth
        self.face, self.side, self.back, self.order, self.edge, self.use_fog = face, side, back, order, edge, fog
        b = path.computeTightBounds()
        self.bounds = (b.left(), b.top(), b.width(), b.height())
        self.anchor = (b.centerX(), b.centerY())
        self.slices = slices

    def depth(self, cam):
        mid = self.plane.offset(self.d / 2).point(*self.anchor)
        return cam.depth(mid) + self.order

    def draw(self, r):
        cam = r.cam
        front, back = self.plane, self.plane.offset(self.d)
        pf, pb = cam.to_cam(front.point(*self.anchor)), cam.to_cam(back.point(*self.anchor))
        if self.slices:
            n = self.slices
        else:
            # slice count from the projected extrusion length at the bounds' corners
            cs = rect_poly(*self.bounds)
            A = cam.to_cam(front.point(cs[:, 0], cs[:, 1])); Bb = cam.to_cam(back.point(cs[:, 0], cs[:, 1]))
            ok = (A[:, 2] > cam.near) & (Bb[:, 2] > cam.near)
            if ok.any():
                L = np.linalg.norm(cam.proj_c(A[ok]) - cam.proj_c(Bb[ok]), axis=1).max()
            else:
                L = OW
            n = int(np.clip(L / 1.2, 2, 260))
        # draw order: the face nearer to the camera is drawn last
        front_is_near = pf[2] <= pb[2]
        ds = np.linspace(self.d, 0.0, n + 1) if front_is_near else np.linspace(0.0, self.d, n + 1)
        side = np.asarray(self.side, np.float32)
        for i, d in enumerate(ds[:-1]):
            u = abs(d) / max(abs(self.d), 1e-9)       # 0 at the face, 1 at the back
            col = side * (1.0 - 0.45 * u)
            pl = self.plane.offset(d)
            PlanePath(pl, self.path, fill(col), bounds=self.bounds, fog=self.use_fog).draw(r)
        # the nearer cap
        cap_d = ds[-1]
        cap = self.plane.offset(cap_d)
        if cap_d == 0.0:
            if isinstance(self.face, dict):
                PlaneImage(cap, self.face["img"], self.face["rect"], clip=self.path, fog=self.use_fog,
                           color_filter=self.face.get("cf")).draw(r)
            else:
                PlanePath(cap, self.path, fill(self.face), bounds=self.bounds, fog=self.use_fog).draw(r)
            if self.edge is not None:
                PlanePath(cap, self.path, stroke(self.edge[0], self.edge[1]), bounds=self.bounds, fog=self.use_fog).draw(r)
        else:
            PlanePath(cap, self.path, fill(self.back if self.back is not None else side * 0.55), bounds=self.bounds,
                      fog=self.use_fog).draw(r)


# ------------------------------------------------------------------ renderer
class Renderer:
    def __init__(self, cam, bg, fog=None):
        self.cam, self.fog = cam, fog
        self.buf = np.zeros((OH, OW, 4), np.uint8)
        info = skia.ImageInfo.Make(OW, OH, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
        self.surf = skia.Surface.MakeRasterDirect(info, self.buf)
        self.canvas = self.surf.getCanvas()
        self.canvas.clear(col4(bg))

    def scale_at(self, plane, pt):
        """Screen px per plane unit at plane point pt (for sampling decisions)."""
        p0 = plane.point(*pt); px = plane.point(pt[0] + 1.0, pt[1])
        a, b = self.cam.to_cam(np.array([p0, px]))
        if a[2] <= self.cam.near or b[2] <= self.cam.near:
            return 4.0
        q = self.cam.proj_c(np.array([a, b]))
        return float(np.linalg.norm(q[1] - q[0]))

    def run(self, items):
        items = [it for it in items if it is not None]
        items.sort(key=lambda it: -it.depth(self.cam))
        for it in items:
            it.draw(self)
        return self.image()

    def image(self):
        return self.buf[..., :3].astype(np.float32) / 255.0


def render(cam, items, bg=PAPER, fog=None):
    r = Renderer(cam, bg, fog)
    return r.run(items)


# ------------------------------------------------------------------ the line
def resample(pts, step):
    """Resample a polyline to (roughly) uniform arc-length spacing. Returns (points, cumulative lengths)."""
    pts = np.asarray(pts, np.float64)
    d = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(d)])
    n = max(2, int(s[-1] / step) + 1)
    ss = np.linspace(0, s[-1], n)
    out = np.stack([np.interp(ss, s, pts[:, k]) for k in range(pts.shape[1])], -1)
    return out, ss


def catmull(pts, n_per=24, closed=False):
    """Catmull-Rom spline through control points (any dimension)."""
    P_ = np.asarray(pts, np.float64)
    out = []
    m = len(P_)
    for i in range(m - 1):
        p0 = P_[max(i - 1, 0)]; p1 = P_[i]; p2 = P_[i + 1]; p3 = P_[min(i + 2, m - 1)]
        for k in range(n_per):
            u = k / n_per
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(P_[-1])
    return np.array(out)


class LinePath:
    """The red line as an arc-length parametrised 3D polyline."""

    def __init__(self, pts, step=4.0):
        self.pts, self.s = resample(pts, step)
        self.length = float(self.s[-1])

    def at(self, s):
        s = float(np.clip(s, 0, self.length))
        return np.array([np.interp(s, self.s, self.pts[:, k]) for k in range(3)])

    def tangent(self, s, ds=8.0):
        a, b = self.at(s - ds), self.at(s + ds)
        d = b - a
        return d / (np.linalg.norm(d) + 1e-12)

    def part(self, s0, s1):
        s0, s1 = max(0.0, s0), min(self.length, s1)
        if s1 <= s0:
            return np.zeros((0, 3))
        m = (self.s > s0) & (self.s < s1)
        return np.vstack([self.at(s0)[None], self.pts[m], self.at(s1)[None]])

    def chunks(self, s0, s1, size=160.0):
        """Split [s0, s1] into pieces for depth sorting."""
        out = []
        a = s0
        while a < s1 - 1e-6:
            b = min(s1, a + size)
            out.append(self.part(a, b + 0.5))
            a = b
        return out


def line_items(lp, s0, s1, width, color=RED, normals=None, chunk=160.0, order=0.0, alpha=1.0, fog=True, blur=0.0):
    return [Ribbon(c, width, color, normals=normals, order=order, alpha=alpha, fog=fog, blur=blur)
            for c in lp.chunks(s0, s1, chunk) if len(c) >= 2]


# ------------------------------------------------------------------ footage helpers
def frame(a, z, t, smooth=False):
    return cx.src_u8(a, z, t, smooth)


_GMEMO = {}


def grade_red(img_u8, keep=1.0, mono_tone=(1.0, 0.985, 0.95), contrast=1.12, lift=0.0):
    """Editorial footage grade: warm monochrome, but reds (kerbs, the line's colour in the world) are kept.
    Phase 3: results for read-only source frames (registry media) are memoised by object identity; the entry keeps the
    input alive, so the identity cannot be reused by another array.  Same function, same input: identical pixels."""
    if not img_u8.flags.writeable:
        k = (id(img_u8), keep, tuple(mono_tone), contrast, lift)
        e = _GMEMO.get(k)
        if e is not None and e[0] is img_u8:
            return e[1]
        out = _grade_red(img_u8, keep, mono_tone, contrast, lift)
        out.flags.writeable = False
        _GMEMO[k] = (img_u8, out)
        if len(_GMEMO) > 160:
            _GMEMO.pop(next(iter(_GMEMO)))
        return out
    return _grade_red(img_u8, keep, mono_tone, contrast, lift)


def _grade_red(img_u8, keep=1.0, mono_tone=(1.0, 0.985, 0.95), contrast=1.12, lift=0.0):
    f = img_u8.astype(np.float32) / 255
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    l = f @ cx.LUMA
    hsv = cv2.cvtColor(img_u8, cv2.COLOR_RGB2HSV).astype(np.float32)
    h, s_, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
    redness = np.clip((np.minimum(h, 180 - h) < 9).astype(np.float32) * smoothstep(0.35, 0.6, s_) * smoothstep(0.25, 0.45, v), 0, 1)
    redness = cv2.GaussianBlur(redness, (0, 0), 1.2 * max(1.0, img_u8.shape[1] / 640.0)) * keep   # in logical px
    mono = np.clip((l[..., None] - 0.45) * contrast + 0.45 + lift, 0, 1) * np.array(mono_tone, np.float32)
    red_t = np.stack([np.clip(l * 1.25 + 0.25, 0, 1) * RED[0] / RED.max(), l * RED[1] * 1.2, l * RED[2] * 1.2 + 0.02], -1)
    red_t = np.clip(f * 0.35 + np.array(RED, np.float32) * np.clip(l * 1.6, 0.35, 1.0)[..., None] * 0.75, 0, 1)
    out = mono * (1 - redness[..., None]) + red_t * redness[..., None]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def grade_film(img_u8, sat=0.9, contrast=1.06, warm=0.02):
    f = img_u8.astype(np.float32) / 255
    f = cx.contrast(cx.sat(f, sat), contrast)
    f = np.clip(f + np.array([warm, warm * 0.4, -warm], np.float32), 0, 1)
    return (f * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ 2D type helpers (screen space, design units)
def mono(canvas, s, x, y, size=22, col=INK, alpha=1.0, anchor=(0, 0), chars=None):
    f = vfont(PLEX, P(size))
    if chars is not None:
        s = s[:max(0, int(chars))]
    if not s:
        return
    w = f.measureText(s)
    m = f.getMetrics()
    cap = m.fCapHeight
    canvas.drawString(s, float(P(x) - anchor[0] * w), float(P(y) + (1 - anchor[1]) * cap), f, fill(col, alpha))


def tc(sec):
    m, s_ = divmod(sec, 60)
    return f"{int(m):02d}:{s_:05.2f}"


# ------------------------------------------------------------------ motion blur by sub-frames
def mblur(fn, t, n=1, shutter=0.5 / 30):
    if n <= 1:
        return fn(t)
    acc = None
    for i in range(n):
        tt = t + (i / (n - 1) - 0.5) * shutter
        f = fn(tt)
        acc = f if acc is None else acc + f
    return acc / n


# ------------------------------------------------------------------ sound: the audible line
def line_tone(dur, speed, pan, sr=None, seed=7, lo=180.0, hi=5200.0, grit=0.0):
    """Band-passed noise whose centre frequency and level follow the line's speed (0..1), panned by `pan`
    (-1..1).  speed, pan: callables of time.  grit > 0 adds a pen-on-paper scratch texture."""
    from scipy.signal import butter, sosfilt
    sr = sr or cx.A.SR
    n = int(dur * sr)
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n).astype(np.float32)
    blk = 256
    out = np.zeros(n, np.float32)
    zi = None
    prev_sos = None
    for i in range(0, n, blk):
        t = i / sr
        v = float(np.clip(speed(t), 0, 1))
        fc = lo * (hi / lo) ** v
        bw = 0.55
        sos = butter(2, [fc * (1 - bw / 2), min(fc * (1 + bw / 2), sr * 0.45)], btype="band", fs=sr, output="sos")
        x = noise[i:i + blk]
        if zi is None or prev_sos is None:
            zi = np.zeros((sos.shape[0], 2))
        y, zi = sosfilt(sos, x, zi=zi)
        prev_sos = sos
        out[i:i + blk] = y * (v ** 1.4)
    if grit > 0:
        env = (rng.random(n // 64 + 1) ** 6).repeat(64)[:n].astype(np.float32)
        env = np.convolve(env, np.ones(32) / 32, "same")
        hp = noise - np.convolve(noise, np.ones(4) / 4, "same")
        tt = np.arange(n) / sr
        vv = np.array([speed(x) for x in tt[::blk]]).repeat(blk)[:n]
        out += grit * hp * env * np.clip(vv, 0, 1)
    out /= (np.abs(out).max() + 1e-9)
    tt = np.arange(0, n, blk) / sr
    pn = np.array([np.clip(pan(x), -1, 1) for x in tt]).repeat(blk)[:n]
    th = (pn + 1) * np.pi / 4
    return np.stack([out * np.cos(th), out * np.sin(th)], 1).astype(np.float32)
