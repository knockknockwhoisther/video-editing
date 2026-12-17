"""Stage 7 / Iteration 2B — S7 rethought: the red line is the force that MAKES the shards.

Three substantially different prototypes, switched with S7V="shard=CUT|DRAW|RAISE" (anything else: the Iteration 2
behaviour in mark.py).  All three take over at the end of the pivot (the line arriving from S6 has just turned to
the 62.2-degree slant, delta 0.916) and hand back the same state at delta 3.56: the four shards black and assembled
from the lock viewpoint, and ONE red line on the slant along c = 901 (B's right edge = D's left edge), which mark.py
then turns level under the wordmark.  S8 is unchanged.

  CUT    THE BLADE.  The line slashes the race image along the mark's own construction lines (nine slant cuts, five
         level cuts).  The off-cuts fall away under gravity; the four pieces that are the mark stay, pull apart in
         depth as prints with thickness (footage still running on them), and ink over on the beats.  The last cut,
         c = 901, is never healed: it stays as the one line.
  DRAW   ONE STROKE.  The line is a pen moving in 3D: it draws D's outline at depth 3500, swoops forward to draw A at
         1500, dives back to B at 2900, forward to C at 1750 and exits up c = 901.  Each outline floods with ink the
         moment it closes.  The camera rides with the pen; the whole trail is one unbroken red line hanging in space
         until the camera reaches the lock view and the drawing collapses into the flat mark.
  RAISE  THE LIFT.  The race image is printed on a paper wall.  The line wipes it off, winds back, then sweeps across
         the wall; behind it the four shards rise out of the wall as black blocks, toward the lens.  The blocks are
         extruded along the lines of sight, so from the lock viewpoint their sides vanish and they read flat: the
         mark.  The line rebounds and settles on c = 901."""
import math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (PAPER, INK, BLACK, RED, PlanePath, PlaneImage, Ribbon, Extruded, Custom, fill, stroke, seg, ease_io,
                ease_expo_out, ease_expo_in, clamp01, Cam)
from exp_d import scr_plane, line_pts, logo, ribbon_on, D0, P0, SHARDS, T_SL, F
from comp7 import PaperFloor, spring
import v7
import light7

HOT = light7.HOT
C901 = None
CARD = np.array([0.975, 0.972, 0.962])
SIDE = np.array([0.80, 0.79, 0.77])
FRAME = (-60.0, -60.0, 1140.0, 1980.0)


def mode():
    m = v7.V.get("shard", "")
    return m if m in ("CUT", "CUT6", "DRAW", "RAISE") else None


def W3(x, y, dep):
    k = dep / F
    return np.stack([(np.asarray(x, float) - 540) * k, (np.asarray(y, float) - 960) * k, np.broadcast_to(dep, np.shape(x)) * 1.0], -1)


@functools.lru_cache(maxsize=1)
def polys():
    cont, asp = cx.logo_contours()
    _, cs, _, y0, _ = logo()
    return {k: np.vstack([poly for poly, _ in cont[k]]) * 840.0 + np.array([120.0, y0]) for k in "ABCD"}


def conv():
    _, cs, _, _, _ = logo()
    return cs["B"][1]


def hero(t, mark):
    img = ol.grade_red(ol.frame(*mark.HERO, mark.hero_st(t)), mono_tone=(0.95, 0.94, 0.91), contrast=1.18)
    return img, wl.cover_rect(640, 268, 1080, 1920, 0.56, 0.5)


def slant_poly(c0, c1, y0=-200.0, y1=2200.0):
    return np.array([[c0 - y0 * T_SL, y0], [c1 - y0 * T_SL, y0], [c1 - y1 * T_SL, y1], [c0 - y1 * T_SL, y1]])


def pth(poly, close=True):
    p = skia.Path()
    p.addPoly([skia.Point(float(x), float(y)) for x, y in poly], close)
    return p


# ------------------------------------------------------------------ cameras (look-at keys; lock view = the origin)
def _look_keys(T, pos, tgt, roll):
    P = PchipInterpolator(T, np.array(pos, float), axis=0)
    G = PchipInterpolator(T, np.array(tgt, float), axis=0)
    R = PchipInterpolator(T, roll)
    return P, G, R


ORIGIN, FRONT = (0, 0, 0), (0, 0, D0)
_CAMS = {
    # the cut flurry is watched nearly square-on (a slow lean in); the fall is watched from above-left
    "CUT": _look_keys([0, 1.0, 1.95, 2.42, 2.78, 3.08, 3.38, 9],
                      [ORIGIN, ORIGIN, (-220, -120, 300), (-480, -300, 420), (-1250, -850, 950), (-480, -340, 380), ORIGIN, ORIGIN],
                      [FRONT, FRONT, (-90, -80, 2200), (-150, -110, 2350), (-200, -140, 2600), (-150, -110, 2400), FRONT, FRONT],
                      [0, 0, -1, -2, -7, -3, 0, 0]),
    # the pen: the camera rides beside it (target pulled towards the head in camera())
    "DRAW": _look_keys([0, 1.0, 1.55, 2.05, 2.55, 3.0, 3.38, 9],
                       [ORIGIN, ORIGIN, (1500, -700, 900), (-900, -1000, 350), (-1300, 300, 700), (700, 400, 500), ORIGIN, ORIGIN],
                       [FRONT, FRONT, (0, -200, 3200), (-200, -200, 2300), (-100, 0, 2600), (-50, 0, 2400), FRONT, FRONT],
                       [0, 0, 4, -5, 3, 2, 0, 0]),
    # the lift: a grazing look across the wall from the right while the blocks rise towards the lens
    "RAISE": _look_keys([0, 1.25, 1.95, 2.55, 3.0, 3.38, 9],
                        [ORIGIN, ORIGIN, (2500, -1100, 1300), (1900, -1700, 800), (800, -700, 250), ORIGIN, ORIGIN],
                        [FRONT, FRONT, (-300, -250, 3300), (-260, -250, 3000), (-150, -150, 2500), FRONT, FRONT],
                        [0, 0, 6, 3, 1, 0, 0]),
}
CAM_END = 3.38


def camera(d):
    if mode() == "CUT6":
        import cut7
        return cut7.camera(d)
    P, G, R = _CAMS[mode()]
    pos, tgt = P(d), G(d)
    if mode() == "DRAW":
        w = seg(d, 1.0, 1.5) * (1 - seg(d, 2.95, CAM_END))
        hs = np.mean([pen_head(d - k * 0.05)[0] for k in range(5)], axis=0)
        tgt = tgt * (1 - 0.55 * w) + hs * 0.55 * w
    return Cam.look(pos, tgt, float(R(d)), F)


# ================================================================== CUT
SLANT_CUTS = [1036.0, 1105.0, 749.0, 554.0, 1008.0, 713.0, 886.0]    # D's notch line first: the line from S6
LEVEL_CUTS = [825.0, 978.0, 630.0, 1090.0, 700.0]
T_CUT0, DT_S, T_LEVEL, DT_L = 0.9155, 0.076, 1.62, 0.076
T_LAST = 3.5 * 0.6105                       # 2.137: the last cut, c = 901, on the half beat
SLASH = 0.085


@functools.lru_cache(maxsize=1)
def cuts():
    out = [("s", c, T_CUT0 + i * DT_S) for i, c in enumerate(SLANT_CUTS)]
    out += [("h", y, T_LEVEL + i * DT_L) for i, y in enumerate(LEVEL_CUTS)]
    out.append(("s", conv(), T_LAST))
    return out


def _clip_half(poly, f):
    """Sutherland-Hodgman: keep f(p) <= 0."""
    out = []
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        fa, fb = f(a), f(b)
        if fa <= 0:
            out.append(a)
        if (fa < 0) != (fb < 0) and fa != fb:
            u = fa / (fa - fb)
            out.append(a + (b - a) * u)
    return np.array(out) if len(out) >= 3 else None


@functools.lru_cache(maxsize=1)
def cells():
    x0, y0, x1, y1 = FRAME
    cl = [(np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]), 0.0)]
    for kind, v, tc in cuts():
        f = (lambda p, v=v: p[0] + p[1] * T_SL - v) if kind == "s" else (lambda p, v=v: p[1] - v)
        g = lambda p, f=f: -f(p)
        nxt = []
        for poly, tl in cl:
            a, b = _clip_half(poly, f), _clip_half(poly, g)
            if a is not None and b is not None:
                nxt += [(a, tc), (b, tc)]
            else:
                nxt.append((poly, tl))
        cl = nxt
    paths, _, _, _, _ = logo()
    uni = skia.Path()
    for k in "ABCD":
        uni = skia.Op(uni, paths[k], skia.PathOp.kUnion_PathOp) or uni
    rng = np.random.default_rng(7)
    out = []
    for poly, tl in cl:
        p = skia.Op(pth(poly), uni, skia.PathOp.kDifference_PathOp)
        if p is None or p.isEmpty():
            continue
        b = p.computeTightBounds()
        if b.width() * b.height() < 40:
            continue
        cxy = poly.mean(0)
        dist = math.hypot(cxy[0] - 450, cxy[1] - 860)
        tf = T_LAST + 0.04 + 0.22 * clamp01(dist / 1300) + 0.06 * rng.random()
        ax = rng.normal(size=3); ax /= np.linalg.norm(ax)
        out.append(dict(path=p, c=cxy, tf=tf, ax=ax, w=math.radians(rng.uniform(50, 150)) * rng.choice([-1, 1]),
                        vx=(cxy[0] - 450) * 0.5 + rng.normal() * 120, vz=rng.uniform(1600, 3200), poly=poly))
    return out


def dim_cf(k):
    """Colour filter: wash the footage towards the paper by k (the off-cuts lose their charge)."""
    if k <= 0.001:
        return None
    a = 1 - k
    p = np.asarray(PAPER, float) * k
    return skia.ColorFilters.Matrix([a, 0, 0, 0, float(p[0]), 0, a, 0, 0, float(p[1]), 0, 0, a, 0, float(p[2]), 0, 0, 0, 1, 0])


def _rot(ax, a):
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


DH = D0
G = 21000.0


def cut_items(d, t, mark, paths, cs):
    items = []
    img, rect = hero(t, mark)
    hp = scr_plane(DH)
    k = DH / F
    moved = skia.Path()
    # off-cuts falling
    for c in cells():
        u = d - c["tf"]
        if u <= 0:
            continue
        moved = skia.Op(moved, c["path"], skia.PathOp.kUnion_PathOp) or moved
        if u > 1.0:
            continue
        Pc = W3(c["c"][0], c["c"][1], DH)
        R = _rot(c["ax"], c["w"] * u)
        ex, ey = R @ np.array([k, 0, 0]), R @ np.array([0, k, 0])
        Pc2 = Pc + np.array([c["vx"] * u, 0.5 * G * u * u - 400 * u, c["vz"] * u])
        O = Pc2 - ex * c["c"][0] - ey * c["c"][1]
        pl = ol.Plane(O, ex, ey)
        a = 1 - seg(u, 0.18, 0.45)
        items.append(PlaneImage(pl, img, rect, clip=c["path"], alpha=a, order=0, fog=False, color_filter=dim_cf(0.62)))
    # the four pieces of the mark: pull apart in depth as prints with thickness, ink over on the beats
    conv_ = seg(d, 3.28, 3.56, ease_io)
    for i, kk in enumerate("ABCD"):
        u = spring(d, T_LAST + 0.10 + 0.05 * i, 1.9, 0.5)
        if u > 0:
            moved = skia.Op(moved, paths[kk], skia.PathOp.kUnion_PathOp) or moved
            dd = DH + (SHARDS[kk] - DH) * u
            pl = scr_plane(dd)
            th = 55.0 * min(1.0, u) * (1 - conv_)
            face = {"img": img, "rect": rect}
            if th > 0.5:
                items.append(Extruded(pl, paths[kk], th, face, SIDE * 0.9, order=-9.5, fog=False, edge=(INK, 1.4 * dd / F)))
            else:
                items.append(PlaneImage(pl, img, rect, clip=paths[kk], order=-9.5, fog=False))
            tfill = 2.95 + i * 0.6105 / 4
            uf = seg(d, tfill, tfill + 0.26, ease_expo_out)
            if uf > 0:
                lo, hi = cs[kk]
                cutc = lo - 4 + (hi - lo + 8) * uf
                half = pth(slant_poly(-3000, cutc))
                sp = skia.Op(paths[kk], half, skia.PathOp.kIntersect_PathOp) or skia.Path()
                items.append(PlanePath(pl, sp, fill(BLACK), order=-11, fog=False))
    # the image that has not moved yet
    if d < 3.0:
        whole = skia.Path(); whole.addRect(skia.Rect.MakeXYWH(*rect))
        rest = skia.Op(whole, moved, skia.PathOp.kDifference_PathOp) if not moved.isEmpty() else whole
        if rest is not None and not rest.isEmpty():
            dim = seg(d, T_LAST - 0.17, T_LAST - 0.02)
            uni = skia.Path()
            for kk in "ABCD":
                uni = skia.Op(uni, paths[kk], skia.PathOp.kUnion_PathOp) or uni
            off = skia.Op(rest, uni, skia.PathOp.kDifference_PathOp)
            lit = skia.Op(rest, uni, skia.PathOp.kIntersect_PathOp)
            if off is not None and not off.isEmpty():
                items.append(PlaneImage(hp, img, rect, clip=off, order=0, fog=False, color_filter=dim_cf(0.62 * dim)))
            if lit is not None and not lit.isEmpty():
                items.append(PlaneImage(hp, img, rect, clip=lit, order=-0.2, fog=False))
    # the cuts: a slash travels the length of the line, leaving a hot incision that cools to a dark kerf
    for j, (kind, v, tc) in enumerate(cuts()):
        if d < tc - 0.001:
            continue
        last = (j == len(cuts()) - 1)
        if j == 0:                                       # the arriving line settles onto D's notch line
            v = v + (1046.0 - v) * (1 - seg(d, 0.916, 0.98))
        def P(s, kind=kind, v=v):
            s = np.asarray(s, float)
            return (np.stack([v - s * T_SL, s], -1) if kind == "s" else np.stack([s, np.full_like(s, v)], -1))
        span = (-500.0, 2400.0) if kind == "s" else (-200.0, 1300.0)
        if j % 2:
            span = span[::-1]
        u = clamp01((d - tc) / SLASH) if j else 1.0
        head = span[0] + (span[1] - span[0]) * ease_expo_out(u)
        if u < 1:
            tail = span[0] + (span[1] - span[0]) * ease_expo_out(max(0.0, u - 0.55))
            ss = np.linspace(tail, head, 14)
            pts = hp.point(*P(ss).T)
            items.append(Ribbon(pts, 26 * k, RED, normals=(0, 0, 1), alpha=0.35, order=-31, fog=False, blur=6))
            items.append(ribbon_on(hp, pts, 12, DH, order=-32))
            items.append(ribbon_on(hp, pts[-3:], 5, DH, col=HOT, order=-33))
        if last:
            continue                                    # the last cut is drawn as the one line below
        cool = seg(d, tc + 0.04, tc + 0.40)
        if d > 2.9 or (u >= 1 and cool >= 1 and d > T_LAST + 0.3):
            continue
        ss = np.linspace(span[0], head, 14)
        pts = hp.point(*P(ss).T)
        col = RED * (1 - cool) + np.asarray(PAPER) * cool
        items.append(ribbon_on(hp, pts, 9 * (1 - cool) + 3.0 * cool, DH, col=col, alpha=1 - seg(d, T_LAST + 0.1, T_LAST + 0.3),
                               order=-30))
    # the one line: c = 901, the last cut, never healed
    if d >= T_LAST:
        u = clamp01((d - T_LAST) / SLASH)
        s1 = -500 + 2900 * ease_expo_out(u)
        ss = np.linspace(-500, s1, 14)
        cc = conv()
        pts = hp.point(cc - ss * T_SL, ss)
        items.append(ribbon_on(hp, pts, 12, DH, order=-34))
        glow = 1 - seg(d, T_LAST + 0.05, T_LAST + 0.6)
        if glow > 0:
            items.append(Ribbon(pts, 40 * k, RED, normals=(0, 0, 1), alpha=0.3 * glow, order=-33.5, fog=False, blur=9))
    return items


# ================================================================== DRAW
def _pt(k, i):
    return polys()[k][i]


@functools.lru_cache(maxsize=1)
def pen_route():
    """[(x, y, depth, tag)] the one stroke, densely resampled; tags mark where each outline closes."""
    P = polys()
    cc = conv()

    def loop(k, start_xy):
        poly = P[k]
        i0 = int(np.argmin(np.hypot(*(poly - np.array(start_xy)).T)))
        seq = np.vstack([poly[i0:], poly[:i0], poly[i0:i0 + 1]])
        return seq

    segs = []   # (points Nx2, depth0, depth1, tag)
    ent = np.array([669.0, 695.0])
    a0 = np.array([ent[0] - (2050 - ent[1]) * T_SL * 0.99 + 11, 2050.0])
    segs.append((np.array([a0, ent]), D0, SHARDS["D"], "in"))
    segs.append((loop("D", ent), SHARDS["D"], SHARDS["D"], "D"))
    segs.append((np.array([ent, (314.0, 825.0)]), SHARDS["D"], SHARDS["A"], "hop"))
    segs.append((loop("A", (314.0, 825.0)), SHARDS["A"], SHARDS["A"], "A"))
    segs.append((np.array([(314.0, 825.0), (312.0, 825.0)]), SHARDS["A"], SHARDS["B"], "hop"))
    b = np.array([(312.0, 825.0), (465.0, 826.0), (385.0, 978.0), (233.0, 978.0), (312.0, 825.0)])
    segs.append((b, SHARDS["B"], SHARDS["B"], "B"))
    segs.append((np.array([(312.0, 825.0), (384.0, 980.0)]), SHARDS["B"], SHARDS["C"], "hop"))
    segs.append((loop("C", (384.0, 980.0)), SHARDS["C"], SHARDS["C"], "C"))
    top = np.array([cc + 540 * T_SL, -540.0])
    segs.append((np.array([(385.0, 978.0), top]), SHARDS["C"], SHARDS["B"], "out"))
    pts, s_tags = [], {}
    s = 0.0
    for poly, d0, d1, tag in segs:
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(poly, axis=0).T))]
        n = max(3, int(L[-1] / 6))
        ls = np.linspace(0, L[-1], n)
        xy = np.stack([np.interp(ls, L, poly[:, 0]), np.interp(ls, L, poly[:, 1])], -1)
        uu = np.clip(ls / max(L[-1], 1e-6), 0, 1)
        dep = d0 + (d1 - d0) * (3 * uu ** 2 - 2 * uu ** 3) if d0 != d1 else np.full(n, d0)
        sl = s + ls
        for p, dd, ss in zip(xy, dep, sl):
            pts.append((p[0], p[1], dd, ss, tag))
        s += L[-1]
        s_tags[tag + str(len(s_tags))] = s
    arr = np.array([(a, b_, c, e) for a, b_, c, e, _ in pts])
    tags = [x[-1] for x in pts]
    return arr, tags, s_tags


# closing times on the beat grid (half beats of 0.305)
HB = 0.6105 / 2


@functools.lru_cache(maxsize=1)
def pen_clock():
    arr, tags, st = pen_route()
    ends = list(st.values())         # cumulative s at the end of each segment
    # segments: in, D, hop, A, hop, B, hop, C, out
    T = [0.916, 1.07, 6 * HB, 6 * HB + 0.13, 7.5 * HB, 7.5 * HB + 0.06, 9 * HB, 9 * HB + 0.08, 10 * HB, 3.30]
    S = [0.0] + ends
    return PchipInterpolator(T, S), dict(D=6 * HB, A=7.5 * HB, B=9 * HB, C=10 * HB)


def pen_s(d):
    f, _ = pen_clock()
    arr, _, _ = pen_route()
    return float(np.clip(f(min(max(d, 0.916), 3.30)), 0, arr[-1, 3]))


def pen_head(d):
    arr, _, _ = pen_route()
    s = pen_s(d)
    i = int(np.searchsorted(arr[:, 3], s))
    i = min(max(i, 1), len(arr) - 1)
    a, b = arr[i - 1], arr[i]
    u = (s - a[3]) / max(b[3] - a[3], 1e-9)
    x, y, dep = a[:3] + (b[:3] - a[:3]) * u
    collapse = seg(d, 3.28, 3.56, ease_io)
    dep = dep + (D0 - dep) * collapse
    return W3(x, y, dep), (x, y, dep)


def draw_items(d, t, mark, paths, cs):
    items = []
    arr, tags, st = pen_route()
    s = pen_s(d)
    _, closes = pen_clock()
    collapse = seg(d, 3.28, 3.56, ease_io)
    # the race image recedes behind the pen and dissolves
    if d < 1.5:
        img, rect = hero(t, mark)
        a = 1 - seg(d, 0.95, 1.45)
        items.append(PlaneImage(scr_plane(8000 + 9000 * seg(d, 0.92, 1.5, ease_expo_in)), img, rect, alpha=a, order=0, fog=False))
    # ink floods each outline from the point where it closes
    for kk in "ABCD":
        tc = closes[kk]
        u = seg(d, tc - 0.01, tc + 0.30, ease_expo_out)
        if u <= 0:
            continue
        dd = SHARDS[kk] + (D0 - SHARDS[kk]) * 0     # shards stay at their depths (the lock view flattens them)
        pl = scr_plane(dd)
        _, (hx, hy, _) = pen_head(tc)
        circ = skia.Path(); circ.addCircle(float(hx), float(hy), 20 + 520 * u)
        sp = skia.Op(paths[kk], circ, skia.PathOp.kIntersect_PathOp) or skia.Path()
        items.append(PlanePath(pl, sp, fill(BLACK), order=-11, fog=False))
    # the trail: one unbroken line, split per segment so it sorts against the shards
    keep = arr[:, 3] <= s
    if collapse > 0:                 # the drawing retracts into its last stroke (c = 901)
        s_out0 = list(st.values())[-2]
        keep &= arr[:, 3] >= s_out0 * collapse * 1.0 + 0 * collapse
    idx = np.nonzero(keep)[0]
    if len(idx) >= 2:
        P3 = arr[idx]
        dep = P3[:, 2] + (D0 - P3[:, 2]) * collapse
        X = W3(P3[:, 0], P3[:, 1], dep)
        hp_ = pen_head(d)[0]
        X = np.vstack([X, hp_])
        dep = np.r_[dep, dep[-1]]
        tg = [tags[i] for i in idx] + [tags[idx[-1]]]
        start = 0
        for j in range(1, len(X) + 1):
            if j == len(X) or tg[j] != tg[start]:
                sl = slice(max(start - 1, 0), j)
                if j - max(start - 1, 0) >= 2:
                    items.append(Ribbon(X[sl], 12 * dep[sl] / F, RED, normals=None, order=-30, fog=False))
                start = j
        # the pen tip
        tip = X[-4:]
        items.append(Ribbon(tip, 5 * dep[-4:] / F, HOT, normals=None, order=-31, fog=False))
        gl = skia.Path();
        items.append(Ribbon(X[-10:], 40 * dep[-10:] / F, RED, normals=None, alpha=0.3 * (1 - collapse), order=-29, fog=False, blur=8))
    # the final line extends downward as the drawing collapses (so mark.py receives a full-length line)
    if d > 3.05:
        u = seg(d, 3.05, 3.50, ease_io)
        cc = conv()
        ss = np.linspace(978, 978 + 1100 * u, 6)
        dd = SHARDS["B"] + (D0 - SHARDS["B"]) * collapse
        pl = scr_plane(dd)
        pts = pl.point(cc - ss * T_SL, ss)
        if u > 0.01:
            items.append(ribbon_on(pl, pts, 12, dd, order=-30))
    return items


# ================================================================== RAISE
WD = 4300.0


def raise_c(d):
    """The line's position (c) on the wall."""
    if d < 0.95:
        return 1046.0
    if d < 1.30:
        return 1046.0 + (-380 - 1046.0) * ease_io(seg(d, 0.95, 1.30, lambda x: x))
    if d < 1.36:
        return -380.0
    if d < 2.30:
        return -380.0 + (1190 + 380) * ease_io(seg(d, 1.36, 2.30, lambda x: x), 2)
    return 1190.0 + (conv() - 1190.0) * spring(d, 2.30, 2.0, 0.42)


@functools.lru_cache(maxsize=1)
def _pass_times():
    ts = np.linspace(1.36, 2.30, 900)
    cs_ = np.array([raise_c(x) for x in ts])
    out = {}
    for k, poly in polys().items():
        lo = (poly[:, 0] + poly[:, 1] * T_SL).min()
        out[k] = float(ts[np.argmax(cs_ >= lo)])
    return out


def rise(k, d):
    return spring(d, _pass_times()[k], 1.7, 0.5)


def _block(k, d):
    """A block extruded from the wall towards the lens along the lines of sight."""
    poly = polys()[k]
    df = WD + (SHARDS[k] - WD) * rise(k, d)
    Fp = W3(poly[:, 0], poly[:, 1], df)
    Bp = W3(poly[:, 0], poly[:, 1], WD)
    L = np.array([-0.55, -0.75, -0.35]); L /= np.linalg.norm(L)

    def draw(r):
        cam = r.cam
        Fc, Bc = cam.to_cam(Fp), cam.to_cam(Bp)
        if (Fc[:, 2] < cam.near).any() or (Bc[:, 2] < cam.near).any():
            return
        fs, bs = cam.proj_c(Fc), cam.proj_c(Bc)
        n = len(poly)
        quads = []
        for i in range(n):
            j = (i + 1) % n
            q3 = np.array([Fp[i], Fp[j], Bp[j], Bp[i]])
            nrm = np.cross(q3[1] - q3[0], q3[3] - q3[0])
            if np.linalg.norm(nrm) < 1e-6:
                continue
            nrm /= np.linalg.norm(nrm)
            cen = q3.mean(0)
            if np.dot(nrm, cen - poly_c) < 0:
                nrm = -nrm
            facing = np.dot(nrm, cam.pos - cen) > 0
            if not facing:
                continue
            sh = 0.16 + 0.30 * max(0.0, float(np.dot(nrm, -L)))
            quads.append((float(np.linalg.norm(cam.to_cam(cen[None])[0])), np.array([fs[i], fs[j], bs[j], bs[i]]), sh))
        quads.sort(key=lambda q: -q[0])
        for _, q, sh in quads:
            r.canvas.drawPath(ol.path_poly(q), fill(np.array([sh, sh * 0.985, sh * 0.97])))
        r.canvas.drawPath(ol.path_poly(fs), fill(BLACK))
    poly_c = np.vstack([Fp, Bp]).mean(0)
    return Custom(poly_c, draw, order=0)


def raise_items(d, t, mark, paths, cs):
    items = []
    wp = scr_plane(WD)
    items.append(PaperFloor(wp, (-2500.0, -2500.0, 6000.0, 7000.0), tile_units=900.0 * WD / D0, fog=False, alpha=1.0))
    g = skia.Path()
    for k in range(-30, 44):
        x = 72 + 39 * k
        g.moveTo(x, -2500); g.lineTo(x, 4500)
    for k in range(-26, 48):
        y = 48 * k
        g.moveTo(-2500, y); g.lineTo(3500, y)
    items.append(PlanePath(wp, g, stroke(ol.RULE, 1.4, 0.6), bounds=(-2500, -2500, 6000, 7000), order=-1, fog=False))
    lc = raise_c(d)
    # the race image, printed on the wall, wiped off by the line's first pass
    if d < 1.32:
        img, rect = hero(t, mark)
        reg = pth(slant_poly(-3000, lc))
        items.append(PlaneImage(wp, img, rect, clip=reg, order=-2, fog=False))
    # the blocks
    for k in "ABCD":
        if rise(k, d) > 0:
            items.append(_block(k, d))
        else:
            pass
    # the line on the wall
    pts = line_pts(wp, lc, -900, 2900, 12)
    items.append(ribbon_on(wp, pts, 12, WD, order=-3))
    if 1.34 < d < 2.8:
        a = seg(d, 1.36, 1.5) * (1 - seg(d, 2.3, 2.8))
        items.append(Ribbon(pts, 50 * WD / F, RED, normals=(0, 0, 1), alpha=0.28 * a, order=-2.5, fog=False, blur=10))
    return items


def items(d, t, mark, paths, cs):
    m = mode()
    if m == "CUT6":                                     # Iteration 2C: six decisive cuts
        import cut7
        return cut7.items(d, t, mark, paths, cs)
    if m == "CUT":
        return cut_items(d, t, mark, paths, cs)
    if m == "DRAW":
        return draw_items(d, t, mark, paths, cs)
    if m == "RAISE":
        return raise_items(d, t, mark, paths, cs)
    return []
