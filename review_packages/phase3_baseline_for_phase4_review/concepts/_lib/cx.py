"""Shared toolkit for the four concept directions.
Footage access (FSRCNN up-res via sb.core), skia vector layers (anti-aliased paths, text, stroke progress),
camera stabilisation + tracking (OpenCV), sound (sb.audio) and the frame-loop encoder (sb.render).
Design units are 1080 x 1920; everything is drawn at OW x OH = 1080*S x 1920*S."""
import os, sys, json, functools, subprocess, re
import numpy as np, cv2, skia

LIB = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(LIB, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from sb.core import (Clip, cover, grain, LUMA, smoothstep, ease_out, ease_in, dir_blur, zoom_blur, bloom,  # noqa
                     halftone, invert, film_burn, upres)
from sb import audio as A  # noqa
from sb import gfx as G  # noqa
from sb.render import render as _render

FONTS = os.path.join(ROOT, "graphics", "fonts")
S = float(os.environ.get("CX_SCALE", "0.5"))
OW, OH = int(1080 * S), int(1920 * S)
FPS = 30
SONG_DROP, BEAT = 11.746, 0.6105
RED = np.array([225, 6, 60], np.float32) / 255


def B(k):
    """Song time of beat k (0 = the drop)."""
    return SONG_DROP + BEAT * k


def P(v):
    """Design units -> output px."""
    return v * S


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


# ------------------------------------------------------------------ footage
_clips = {}


def clip(a, z, smooth=False):
    """The shot (a, z).  Its media comes from the ONE LINE media registry when one is active (OL_MEDIA_REGISTRY),
    otherwise from the original source file, exactly as before."""
    k = (round(a, 3), round(z, 3), smooth)
    if k not in _clips:
        media = None
        if os.environ.get("OL_MEDIA_REGISTRY", "off") not in ("", "off"):
            sys.path.insert(0, os.path.join(ROOT, "one_line", "_lib"))
            import media as _media
            m = _media.resolve(a, z)
            if m and m["media_id"] != "MEDIA_SRC":
                media = (m["path"], m["w"], m["h"], m["offset_s"])
        _clips[k] = Clip(a, z, smooth, media=media)
    return _clips[k]


def src(a, z, t, smooth=False):
    """Raw source frame (268 x 640) as float 0..1. smooth=True: 96 fps motion-interpolated (slow motion)."""
    f = clip(a, z, smooth).frame(min(max(t, a), z))
    return f.astype(np.float32) / 255 if f.dtype == np.uint8 else f


def src_u8(a, z, t, smooth=False):
    f = clip(a, z, smooth).frame(min(max(t, a), z))
    return f if f.dtype == np.uint8 else (np.clip(f, 0, 1) * 255).astype(np.uint8)


def foot(a, z, t, w, h, cx=0.5, cy=0.5, zoom=1.0, angle=0.0, smooth=False):
    """Footage frame covered into a w x h px box around source point (cx, cy)."""
    return cover(np.ascontiguousarray(src_u8(a, z, t, smooth)), int(w), int(h), cx, cy, zoom, angle=angle)


def blank(col=(0, 0, 0), w=None, h=None):
    c = np.empty((h or OH, w or OW, 3), np.float32)
    c[:] = col
    return c


def sat(img, s):
    l = (img @ LUMA)[..., None]
    return np.clip(l + (img - l) * s, 0, 1)


def contrast(img, c, pivot=0.45):
    return np.clip((img - pivot) * c + pivot, 0, 1)


def paste(canvas, img, x, y, mask=None, opacity=1.0):
    H_, W_ = canvas.shape[:2]
    h, w = img.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x1 <= x0 or y1 <= y0:
        return canvas
    s = img[y0 - y:y1 - y, x0 - x:x1 - x]
    a = opacity if mask is None else mask[y0 - y:y1 - y, x0 - x:x1 - x, None] * opacity
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a) + s * a
    return canvas


# ------------------------------------------------------------------ type
_KEEP = []


@functools.lru_cache(maxsize=64)
def face(name, wght=None):
    tf = skia.Typeface.MakeFromFile(os.path.join(FONTS, name))
    if wght is not None:
        C = skia.FontArguments.VariationPosition.Coordinate
        coords = skia.FontArguments.VariationPosition.Coordinates([C(0x77676874, float(wght))])
        pos = skia.FontArguments.VariationPosition(coords)  # keep `coords` alive until makeClone (pybind lifetime)
        args = skia.FontArguments(); args.setVariationDesignPosition(pos)
        tf = tf.makeClone(args)
        _KEEP.append((coords, pos, args))
    return tf


INTER = "Inter-VF.ttf"
PLEX = "IBMPlexMono-Medium.ttf"
SERIF = "InstrumentSerif-Regular.ttf"
SERIF_I = "InstrumentSerif-Italic.ttf"
UNB = "Unbounded-VF.ttf"


def font(name, size_design, wght=None):
    f = skia.Font(face(name, wght), P(size_design))
    f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
    return f


def glyph_layout(text, fnt, tracking=0.0):
    """Per-glyph (char, x_offset, advance) in px for a string, with tracking as a fraction of the size."""
    gl = fnt.textToGlyphs(text)
    adv = fnt.getWidths(gl)
    out, x = [], 0.0
    for ch, g, a in zip(text, gl, adv):
        out.append((ch, g, x, a))
        x += a + tracking * fnt.getSize()
    width = x - tracking * fnt.getSize() if out else 0
    return out, width


def text_bounds(text, fnt):
    r = skia.Rect()
    fnt.measureText(text, skia.TextEncoding.kUTF8, r)
    return r


# ------------------------------------------------------------------ vector layer
class Vec:
    """An RGBA skia raster layer (premultiplied), composited over a float RGB canvas."""

    def __init__(self, w=None, h=None):
        self.w, self.h = w or OW, h or OH
        self.a = np.zeros((self.h, self.w, 4), np.uint8)
        info = skia.ImageInfo.Make(self.w, self.h, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType)
        self.surf = skia.Surface.MakeRasterDirect(info, self.a)
        self.c = self.surf.getCanvas()

    @staticmethod
    def paint(col, alpha=1.0, stroke=None, cap="butt", join="miter", blend=None, blur=0):
        c = np.clip(np.asarray(col, np.float32), 0, 1)
        p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(float(c[0]), float(c[1]), float(c[2]), float(alpha)))
        if stroke is not None:
            p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(float(stroke))
            p.setStrokeCap({"butt": skia.Paint.kButt_Cap, "round": skia.Paint.kRound_Cap, "square": skia.Paint.kSquare_Cap}[cap])
            p.setStrokeJoin({"miter": skia.Paint.kMiter_Join, "round": skia.Paint.kRound_Join, "bevel": skia.Paint.kBevel_Join}[join])
        if blur:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        return p

    def rgba(self):
        return self.a.astype(np.float32) / 255

    def alpha(self):
        return self.a[..., 3].astype(np.float32) / 255

    def over(self, canvas, opacity=1.0):
        f = self.rgba()
        a = f[..., 3:4] * opacity
        canvas *= (1 - a)
        canvas += f[..., :3] * opacity
        return canvas

    # -- primitives (px coordinates)
    def poly(self, pts, paint, close=True):
        path = path_from(pts, close)
        self.c.drawPath(path, paint)
        return path

    def line(self, p0, p1, paint):
        self.c.drawLine(float(p0[0]), float(p0[1]), float(p1[0]), float(p1[1]), paint)

    def rect(self, x, y, w, h, paint):
        self.c.drawRect(skia.Rect.MakeXYWH(float(x), float(y), float(w), float(h)), paint)

    def circle(self, x, y, r, paint):
        self.c.drawCircle(float(x), float(y), float(r), paint)

    def text(self, s, x, y, fnt, paint, anchor=(0, 0), tracking=0.0, rotate=0.0, per_glyph=None):
        """Draw text with its bounding box anchored at (x, y) (anchor fractions of width / cap-height box).
        per_glyph(i, ch) -> (dx, dy, alpha) for kinetic type."""
        lay, width = glyph_layout(s, fnt, tracking)
        m = fnt.getMetrics()
        cap = m.fCapHeight if m.fCapHeight > 0 else -m.fAscent * 0.72
        ox = x - anchor[0] * width
        base = y + (1 - anchor[1]) * cap  # anchor y 0 -> cap top at y, 1 -> baseline at y
        self.c.save()
        if rotate:
            self.c.rotate(float(rotate), float(x), float(y))
        for i, (ch, g, gx, adv) in enumerate(lay):
            dx, dy, al = (0, 0, 1.0) if per_glyph is None else per_glyph(i, ch)
            if al <= 0:
                continue
            pp = skia.Paint(paint)
            pp.setAlphaf(paint.getAlphaf() * al)
            self.c.drawString(ch, float(ox + gx + dx), float(base + dy), fnt, pp)
        self.c.restore()
        return ox, base - cap, width, cap

    def stroke_progress(self, path, paint, p0, p1):
        """Draw the part of `path` between fractions p0..p1 of its length."""
        meas = skia.PathMeasure(path, False)
        segs, total = [], 0.0
        while True:
            L = meas.getLength()
            segs.append(L); total += L
            if not meas.nextContour():
                break
        meas = skia.PathMeasure(path, False)
        a, b_ = p0 * total, p1 * total
        acc = 0.0
        for L in segs:
            lo, hi = max(a - acc, 0), min(b_ - acc, L)
            if hi > lo:
                dst = skia.Path()
                meas.getSegment(lo, hi, dst, True)
                self.c.drawPath(dst, paint)
            acc += L
            meas.nextContour()
        return total


def path_from(pts, close=False):
    path = skia.Path()
    pts = [(float(x), float(y)) for x, y in pts]
    if not pts:
        return path
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    if close:
        path.close()
    return path


def smooth_path(pts, close=False):
    """Catmull-Rom through points -> cubic skia path."""
    pts = [np.asarray(p, np.float64) for p in pts]
    path = skia.Path()
    if len(pts) < 3:
        return path_from([tuple(p) for p in pts], close)
    path.moveTo(*pts[0])
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else pts[i + 1]
        c1 = p1 + (p2 - p0) / 6
        c2 = p2 - (p3 - p1) / 6
        path.cubicTo(*c1, *c2, *p2)
    if close:
        path.close()
    return path


def mask_layer(draw, w=None, h=None):
    """Run draw(vec) and return its alpha as a float mask."""
    v = Vec(w, h)
    draw(v)
    return v.alpha()


# ------------------------------------------------------------------ logo (vector outlines from the supplied file)
@functools.lru_cache(maxsize=1)
def logo_contours():
    """The supplied logo split into shards A-D and wordmark W, as polygon contours normalised to the logo's
    width (x 0..1, y 0..h/w). Extracted from sb.gfx.logo_parts (traced from source/logo/logo_original.jpg)."""
    parts = G.logo_parts()
    H_, W_ = parts["W"].shape
    out = {}
    for k in "ABCDW":
        m = (parts[k] > 0.5).astype(np.uint8)
        cs, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        polys = []
        for i, c in enumerate(cs):
            if cv2.contourArea(c) < 40:
                continue
            eps = 0.0015 * cv2.arcLength(c, True)
            c = cv2.approxPolyDP(c, eps, True)[:, 0, :].astype(np.float64)
            hole = hier[0][i][3] >= 0
            polys.append((c / W_, hole))
        out[k] = polys
    return out, H_ / W_


def logo_path(keys, x, y, width):
    """skia path of logo parts at top-left (x, y) px and given px width (holes via even-odd)."""
    cont, _ = logo_contours()
    path = skia.Path(); path.setFillType(skia.PathFillType.kEvenOdd)
    for k in keys:
        for poly, _hole in cont[k]:
            pts = poly * width + np.array([x, y])
            path.moveTo(*pts[0])
            for p in pts[1:]:
                path.lineTo(*p)
            path.close()
    return path


# ------------------------------------------------------------------ motion analysis (cached in each concept's graphics/)
def stabilise(a, z, fps=24, ref_t=None, cache=None):
    """Per-frame 3x3 homography mapping each source frame into the reference frame's coordinates
    (ORB features + RANSAC; the moving bike is rejected as an outlier). Chained frame-to-frame."""
    if cache and os.path.exists(cache):
        d = json.load(open(cache))
        return d["ts"], [np.array(h) for h in d["H"]]
    ts = list(np.arange(a, z + 1e-6, 1 / fps))
    orb = cv2.ORB_create(1500)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    grays = [cv2.cvtColor(src_u8(a, z, t), cv2.COLOR_RGB2GRAY) for t in ts]
    Hs = [np.eye(3)]
    for i in range(1, len(ts)):
        k1, d1 = orb.detectAndCompute(grays[i - 1], None)
        k2, d2 = orb.detectAndCompute(grays[i], None)
        Hrel = np.eye(3)
        if d1 is not None and d2 is not None:
            ms = bf.match(d2, d1)
            if len(ms) > 12:
                p2 = np.float32([k2[m.queryIdx].pt for m in ms]); p1 = np.float32([k1[m.trainIdx].pt for m in ms])
                M, inl = cv2.estimateAffinePartial2D(p2, p1, method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    Hrel = np.vstack([M, [0, 0, 1]])
        Hs.append(Hs[-1] @ Hrel)
    ri = 0 if ref_t is None else int(np.argmin([abs(t - ref_t) for t in ts]))
    inv = np.linalg.inv(Hs[ri])
    Hs = [inv @ h for h in Hs]
    if cache:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        json.dump({"ts": [float(t) for t in ts], "H": [h.tolist() for h in Hs]}, open(cache, "w"))
    return ts, Hs


def track(a, z, t0, box, fps=24, cache=None):
    """CSRT tracker from source time t0 with initial box (x, y, w, h in source px), forward to z.
    Returns list of (t, cx, cy, w, h)."""
    if cache and os.path.exists(cache):
        return [tuple(r) for r in json.load(open(cache))]
    tr = cv2.TrackerCSRT_create()
    ts = list(np.arange(t0, z + 1e-6, 1 / fps))
    f0 = cv2.cvtColor(src_u8(a, z, ts[0]), cv2.COLOR_RGB2BGR)
    tr.init(f0, tuple(int(v) for v in box))
    out = [(ts[0], box[0] + box[2] / 2, box[1] + box[3] / 2, box[2], box[3])]
    for t in ts[1:]:
        ok, bb = tr.update(cv2.cvtColor(src_u8(a, z, t), cv2.COLOR_RGB2BGR))
        if ok:
            out.append((t, bb[0] + bb[2] / 2, bb[1] + bb[3] / 2, bb[2], bb[3]))
    if cache:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        json.dump([list(map(float, r)) for r in out], open(cache, "w"))
    return out


def interp_H(ts, Hs, t):
    ts = np.asarray(ts)
    i = int(np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 2))
    u = float(np.clip((t - ts[i]) / (ts[i + 1] - ts[i]), 0, 1))
    return Hs[i] * (1 - u) + Hs[i + 1] * u


def interp_track(tr, t):
    ts = np.array([r[0] for r in tr])
    return tuple(float(np.interp(t, ts, [r[i] for r in tr])) for i in range(1, 5))


# ------------------------------------------------------------------ sound
class Sound:
    """Music window starting at song time song_t0, plus fx/eng buses; written loudness-normalised."""

    def __init__(self, dur, song_t0, music_db=-1.0):
        self.dur, self.t0 = dur, song_t0
        self.m = A.Mix(dur)
        self.music = A.load(A.MUSIC, song_t0, dur)
        self.music_db = music_db

    def song(self, song_t):
        """Local time of a song time."""
        return song_t - self.t0

    def fx(self, t, x, db=0.0):
        self.m.add("fx", t, x, db)

    def eng(self, t, src_t, dur, db=0.0, fade=0.02, speed=1.0):
        x = A.footage(src_t, dur * speed, fade=fade)
        if speed != 1.0:
            n = int(dur * A.SR)
            idx = np.linspace(0, len(x) - 1, n)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1).astype(np.float32)
        self.m.add("eng", t, x, db)

    def write(self, path, target=-14.0, music_env=None, prep=None):
        mus = self.music.copy()
        if music_env is not None:  # callable(t array) -> gain
            tt = np.arange(len(mus)) / A.SR
            mus *= np.asarray(music_env(tt), np.float32)[:, None]
        self.m.bus["music"][:] = 0
        self.m.add("music", 0, mus)
        if prep:
            prep(self.m)
        trim = 0.0
        for _ in range(3):
            x = self.m.render({"music": self.music_db + trim, "fx": trim, "eng": trim})
            n = len(x); k = int(0.01 * A.SR)
            x[-k:] *= np.linspace(1, 0, k)[:, None]
            x = tp_limit(x)
            A.write_wav(path, x)
            i, tp = lufs(path)
            if abs(i - target) < 0.5:
                break
            trim += target - i
        return i, tp


def tp_limit(x, ceiling_db=-2.0, os_=4):
    """True-peak limiter: gain envelope computed on a 4x oversampled signal so inter-sample peaks are caught."""
    from scipy.signal import resample_poly
    up = resample_poly(x, os_, 1, axis=0)
    c = 10 ** (ceiling_db / 20)
    peak = np.abs(up).max(1)
    need = np.minimum(1.0, c / np.maximum(peak, 1e-9))
    need = need.reshape(-1, os_).min(1)[:len(x)]          # per original sample
    # look-ahead hold + smooth release so the gain never lags a peak
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(need, size=int(0.004 * A.SR) * 2 + 1)
    g = np.minimum(g, uniform_filter1d(g, int(0.004 * A.SR)))
    return (x * g[:, None]).astype(np.float32)


def lufs(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])
    return i, tp


# ------------------------------------------------------------------ output
def render(fn, dur, out, wav=None, grain_amt=0.03):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return _render(lambda t, ctx: np.clip(fn(t, ctx), 0, 1), 0.0, dur, S, out, wav_path=wav, crf=17, grain_amt=grain_amt)


def stills(fn, times, out, cols=None):
    """Render frames at local times to a labelled sheet (for checking before a full render)."""
    from sb.render import Ctx
    ims = []
    for t in times:
        ctx = Ctx(S); ctx.frame = int(round(t * FPS))
        im = (np.clip(fn(t, ctx), 0, 1) * 255).astype(np.uint8)
        im = cv2.resize(im, (OW // 2, OH // 2), interpolation=cv2.INTER_AREA)
        cv2.putText(im, f"{t:.2f}", (6, 18), 0, 0.5, (255, 200, 0), 1, cv2.LINE_AA)
        ims.append(im)
    cols = cols or len(ims)
    rows = [np.hstack(ims[i:i + cols] + [np.zeros_like(ims[0])] * (cols - len(ims[i:i + cols]))) for i in range(0, len(ims), cols)]
    cv2.imwrite(out, cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    return out


# ------------------------------------------------------------------ affine photo placement
def place(img_u8, M, w=None, h=None, interp=cv2.INTER_CUBIC):
    """Warp a source frame onto a w x h canvas with the 2x3 affine M (source px -> output px).
    Up-res first (FSRCNN) when enlarging. Returns (rgb float, alpha mask float) with anti-aliased edges."""
    w, h = w or OW, h or OH
    M = np.asarray(M, np.float64)[:2]
    s = float(np.sqrt(abs(np.linalg.det(M[:, :2]))))
    img_u8 = np.ascontiguousarray(img_u8)
    up = upres(img_u8, s) if s > 1.2 else img_u8
    k = up.shape[1] / img_u8.shape[1]
    M2 = M.copy(); M2[:, :2] /= k
    rgb = cv2.warpAffine(up, M2, (w, h), flags=interp, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
    ones = np.ones((up.shape[0], up.shape[1]), np.float32)
    # 1px soft border so the warped edge is anti-aliased
    ones[0, :] = ones[-1, :] = ones[:, 0] = ones[:, -1] = 0.5
    a = cv2.warpAffine(ones, M2, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return rgb, a


def affine(scale=1.0, angle_deg=0.0, src_pt=(0, 0), dst_pt=(0, 0)):
    """2x3 affine: rotate+scale about src_pt, then move src_pt to dst_pt (angle counter-clockwise on screen)."""
    th = np.radians(angle_deg)
    c, s_ = np.cos(th) * scale, np.sin(th) * scale
    R = np.array([[c, s_], [-s_, c]])
    t = np.asarray(dst_pt, np.float64) - R @ np.asarray(src_pt, np.float64)
    return np.hstack([R, t[:, None]])


def compose(A2, B2):
    """A2 @ B2 for 2x3 affines (apply B first)."""
    A3 = np.vstack([A2, [0, 0, 1]]); B3 = np.vstack([B2, [0, 0, 1]])
    return (A3 @ B3)[:2]


def stabilise_bg(a, z, trk, fps=24, ref_t=None, cache=None, pad=1.6):
    """Like stabilise(), but features inside the tracked subject box (scaled by `pad`) are ignored, so the
    homography follows the background (camera pan/zoom) rather than the bike."""
    if cache and os.path.exists(cache):
        d = json.load(open(cache))
        return d["ts"], [np.array(h) for h in d["H"]]
    ts = list(np.arange(a, z + 1e-6, 1 / fps))
    orb = cv2.ORB_create(3000, fastThreshold=7)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    def prep(t):
        g = cv2.cvtColor(src_u8(a, z, t), cv2.COLOR_RGB2GRAY)
        g = cv2.createCLAHE(3.0, (8, 8)).apply(g)
        m = np.full(g.shape, 255, np.uint8)
        x, y, w, h = interp_track(trk, t)
        cv2.rectangle(m, (int(x - w * pad / 2), int(y - h * pad / 2)), (int(x + w * pad / 2), int(y + h * pad / 2)), 0, -1)
        m[:12] = 0; m[-14:] = 0  # letterbox edges / burned-in corner bug
        return orb.detectAndCompute(g, m)
    feats = [prep(t) for t in ts]
    Hs = [np.eye(3)]
    for i in range(1, len(ts)):
        (k1, d1), (k2, d2) = feats[i - 1], feats[i]
        Hrel = np.eye(3)
        if d1 is not None and d2 is not None and len(k1) > 8 and len(k2) > 8:
            ms = bf.match(d2, d1)
            if len(ms) > 10:
                p2 = np.float32([k2[m.queryIdx].pt for m in ms]); p1 = np.float32([k1[m.trainIdx].pt for m in ms])
                M, inl = cv2.estimateAffinePartial2D(p2, p1, method=cv2.RANSAC, ransacReprojThreshold=1.5)
                if M is not None:
                    Hrel = np.vstack([M, [0, 0, 1]])
        Hs.append(Hs[-1] @ Hrel)
    ri = 0 if ref_t is None else int(np.argmin([abs(t - ref_t) for t in ts]))
    inv = np.linalg.inv(Hs[ri])
    Hs = [inv @ h for h in Hs]
    if cache:
        json.dump({"ts": [float(t) for t in ts], "H": [h.tolist() for h in Hs]}, open(cache, "w"))
    return ts, Hs
