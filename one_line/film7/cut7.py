"""Stage 7 / Iteration 2C — S7 CUT, precision version: six decisive cuts.

The blade is the one red line.  Between strikes it is lifted off the race image (its shadow on the image shows the
gap), it turns and slides to the next cut, holds for an instant, then drops.  On contact the line flashes along its
length, the image splits (a paper kerf opens, the outer piece slips away and loses its charge): the mark is sculpted
from the outside in.

  1  ARRIVAL   c = 1036  D's notch line.  The line from S6 presses into the image: the line becomes a blade.
  2  CEILING   y = 630   the top of A and D.  Everything above loses its charge.
  3  FLOOR     y = 1090  the bottom of C.  Everything below.
  4  LEFT WALL c = 554   A's outer edge.
  5  RIGHT WALL c = 1105 D's outer edge.
  6  SPINE     c = 901   B's right edge = D's left edge.  The release: the strike runs round all four outlines at once,
                         the stencil remnant and the frame fall away, the four pieces separate in depth as prints,
                         each turning to its own racing image, and ink into black from the line.  The spine is never
                         lifted again: it contracts onto the mark and becomes the line under the wordmark (mark.py).

Timing variants (S7V="cutT=E|P|A"):  E even half-beats; P phrased in pairs with a held breath before the release;
A accelerating into an earlier release (longer aftermath)."""
import math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import ol, wl
from ol import (PAPER, INK, BLACK, RED, PlanePath, PlaneImage, Ribbon, Extruded, fill, stroke, seg, ease_io,
                ease_expo_out, ease_expo_in, clamp01, Cam)
from exp_d import scr_plane, logo, ribbon_on, D0, SHARDS, FOOT, T_SL, F, LOCK
from comp7 import spring
import v7
import light7

HOT = light7.HOT
SL = math.radians(wl.SLANT)
HB = 0.6105 / 2
DH = D0
SIDE = np.array([0.80, 0.79, 0.77])

CUTS = [("s", 1036.0, "ARRIVAL"), ("h", 630.0, "CEILING"), ("h", 1090.0, "FLOOR"), ("s", 554.0, "LEFT"),
        ("s", 1105.0, "RIGHT"), ("s", None, "SPINE")]
TIMES = {
    "E": [0.916, 1.221, 1.526, 1.831, 2.137, 2.442],                 # half beats 3..8
    "P": [0.916, 1.221, 1.374, 1.679, 1.831, 2.289],                 # pairs on quarter beats, a held breath, release
    "A": [0.916, 1.297, 1.603, 1.832, 1.984, 2.137],                 # tightening into an early release
}
LIFT = 170.0


def variant():
    return v7.V.get("cutT", "P")


def T():
    return TIMES[variant()]


def REL():
    return T()[-1]


def conv():
    _, cs, _, _, _ = logo()
    return cs["B"][1]


def cuts():
    return [(k, (conv() if v is None else v), nm, t) for (k, v, nm), t in zip(CUTS, T())]


# ------------------------------------------------------------------ geometry
def line_state(kind, v):
    """(angle rad, anchor xy) of a cut line in design coordinates (y down)."""
    if kind == "s":
        return SL, np.array([v - 960 * T_SL, 960.0])
    return 0.0, np.array([540.0, v])


def line_pts2(theta, anchor, half=1750.0, n=9):
    d = np.array([math.cos(theta), -math.sin(theta)])
    s = np.linspace(-half, half, n)
    return anchor[None, :] + s[:, None] * d[None, :]


def halfplane(kind, v, side):
    """Region beyond a cut line.  side=+1: c > v (right of slant) / y > v (below level)."""
    big = 6000.0
    if kind == "s":
        return slant_region(v, v + big) if side > 0 else slant_region(v - big, v)
    p = skia.Path()
    p.addRect(skia.Rect.MakeLTRB(-big, v if side > 0 else -big, big, big if side > 0 else v))
    return p


def slant_region(c0, c1, y0=-3000.0, y1=5000.0):
    p = skia.Path()
    p.addPoly([skia.Point(c0 - y0 * T_SL, y0), skia.Point(c1 - y0 * T_SL, y0), skia.Point(c1 - y1 * T_SL, y1),
               skia.Point(c0 - y1 * T_SL, y1)], True)
    return p


def op(a, b, o):
    r = skia.Op(a, b, o)
    return r if r is not None else skia.Path()


U, I_, D_ = skia.PathOp.kUnion_PathOp, skia.PathOp.kIntersect_PathOp, skia.PathOp.kDifference_PathOp


@functools.lru_cache(maxsize=1)
def regions():
    """The frame regions the cuts make: four outer regions (each beyond one of cuts 2-5, in cut order), and the
    interior remnant (the parallelogram band minus the mark) split by the two slant cuts inside it."""
    paths, _, _, _, _ = logo()
    frame = skia.Path(); frame.addRect(skia.Rect.MakeLTRB(-400, -400, 1480, 2320))
    taken = skia.Path()
    outer = []
    specs = [(1, "h", 630.0, -1, (0.0, -1.0)), (2, "h", 1090.0, +1, (0.0, 1.0)),
             (3, "s", 554.0, -1, (-1.0, -T_SL)), (4, "s", 1105.0, +1, (1.0, T_SL))]
    for i, kind, v, side, nrm in specs:
        r = op(op(frame, halfplane(kind, v, side), I_), taken, D_)
        taken = op(taken, r, U)
        n = np.array(nrm); n /= np.linalg.norm(n)
        outer.append(dict(i=i, path=r, n=n))
    inner = op(frame, taken, D_)
    mark = skia.Path()
    for k in "ABCD":
        mark = op(mark, paths[k], U)
    rem = op(inner, mark, D_)
    parts = []
    cc = conv()
    for a, b in ((-6000.0, cc), (cc, 1036.0), (1036.0, 6000.0)):
        p = op(rem, slant_region(a, b), I_)
        if not p.isEmpty():
            parts.append(p)
    return outer, inner, mark, parts


# ------------------------------------------------------------------ the blade's clock
def blade(d):
    """-> (theta, anchor, lift, contact index or None, u since contact)."""
    cl = cuts()
    if d < cl[0][3]:
        k, v, _, _ = cl[0]
        th, an = line_state(k, v)
        return th, an, 0.0, None, 0.0
    for i, (k, v, nm, ts) in enumerate(cl):
        nxt = cl[i + 1] if i + 1 < len(cl) else None
        if nxt is None or d < nxt[3]:
            th0, an0 = line_state(k, v)
            if i == 0:                                  # the S6 line settles from 1046 onto the notch line
                an0 = an0 + np.array([(1046.0 - 1036.0) * (1 - seg(d, 0.916, 0.98)), 0.0])
            if nxt is None:
                return th0, an0, 0.0, i, d - ts         # the spine is never lifted again
            gap = nxt[3] - ts
            dwell, lift_t = min(0.10, 0.30 * gap), min(0.10, 0.25 * gap)
            hover, drop = min(0.09, 0.22 * gap), min(0.035, 0.12 * gap)
            t_move0, t_move1 = ts + dwell + lift_t * 0.6, nxt[3] - hover - drop
            th1, an1 = line_state(nxt[0], nxt[1])
            if d < ts + dwell:
                return th0, an0, 0.0, i, d - ts
            lift = LIFT * seg(d, ts + dwell, ts + dwell + lift_t, ease_expo_out)
            u = seg(d, t_move0, t_move1, ease_io)
            th = th0 + (th1 - th0) * u
            an = an0 + (an1 - an0) * u
            if d > nxt[3] - drop:
                lift = LIFT * (1 - seg(d, nxt[3] - drop, nxt[3], ease_expo_in))
            return th, an, lift, i, d - ts
    return 0.0, np.zeros(2), 0.0, None, 0.0


def struck(d, i):
    return d >= cuts()[i][3]


# ------------------------------------------------------------------ camera
def _keys():
    R = REL()
    TT = [0, 0.9, R - 0.05, R + 0.35, (R + 0.35 + 3.38) / 2, 3.38, 9]
    pos = [(0, 0, 0), (0, 0, 0), (-170, -60, 260), (-950, -640, 720), (-430, -300, 360), (0, 0, 0), (0, 0, 0)]
    tgt = [(0, 0, D0), (0, 0, D0), (-60, -40, 2200), (-200, -140, 2600), (-150, -110, 2400), (0, 0, D0), (0, 0, D0)]
    rol = [0, 0, -0.6, -6, -2.5, 0, 0]
    return (PchipInterpolator(TT, np.array(pos, float), axis=0), PchipInterpolator(TT, np.array(tgt, float), axis=0),
            PchipInterpolator(TT, rol))


_KC = {}


def camera(d):
    v = variant()
    if v not in _KC:
        _KC[v] = _keys()
    P, G, R = _KC[v]
    return Cam.look(P(d), G(d), float(R(d)), F)


# ------------------------------------------------------------------ drawing helpers
def dim_cf(k):
    if k <= 0.001:
        return None
    a = 1 - k
    # Iteration 4 experiment X3 (S7V "s7rel=INK"): a cut-off region loses its charge into ink, not into paper-grey,
    # so the mark stays lit against a darkening frame and the paper arrives as a change of light when the pieces fall
    p = np.asarray(INK if v7.on("s7rel", "INK") else PAPER, float) * k
    return skia.ColorFilters.Matrix([a, 0, 0, 0, float(p[0]), 0, a, 0, 0, float(p[1]), 0, 0, a, 0, float(p[2]), 0, 0, 0, 1, 0])


def shifted(pl, dx, dy):
    return ol.Plane(pl.O + pl.ex * dx + pl.ey * dy, pl.ex, pl.ey)


def _rot(ax, a):
    K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def falling_plane(c, u, k, vx, vz, ax, w, g=13000.0):
    Pc = np.array([(c[0] - 540) * k, (c[1] - 960) * k, DH])
    R = _rot(ax, w * u)
    ex, ey = R @ np.array([k, 0, 0]), R @ np.array([0, k, 0])
    Pc2 = Pc + np.array([vx * u, 0.5 * g * u * u - 250 * u, vz * u])
    return ol.Plane(Pc2 - ex * c[0] - ey * c[1], ex, ey)


def kerf_band(kind, v, w):
    if kind == "s":
        return slant_region(v - w, v + w)
    p = skia.Path(); p.addRect(skia.Rect.MakeLTRB(-3000, v - w, 4000, v + w)); return p


# ------------------------------------------------------------------ Iteration 5 experiment P3 (S7V "s7print=ON")
# The four pieces are physical prints: a soft key light from behind the camera, high and to the left, casts each
# print's shadow onto the paper (scr_plane(9000)).  Prints at different depths throw shadows at different offsets
# (depth you can read), the shadows breathe as the camera orbits (true parallax, they are projected, not offset in
# 2D), and they tighten and vanish as the prints converge and land (3.28-3.56).
PAPER_D = 4300.0           # the shadow-catching plane: just behind the deepest print (the paper reads as one surface)
L_PRINT = np.array([0.07, 0.11, 1.0]) / np.linalg.norm([0.07, 0.11, 1.0])


def print_shadow(pl, path, dd, d, R, conv_):
    gp = scr_plane(PAPER_D)
    k9 = PAPER_D / F

    def S(x, y):
        P = pl.point(x, y)
        Q = P + L_PRINT * (PAPER_D - P[2]) / L_PRINT[2]
        r = Q - gp.O
        return np.array([r @ gp.ex / (gp.ex @ gp.ex), r @ gp.ey / (gp.ey @ gp.ey)])
    o, a, b = S(0, 0), S(1, 0), S(0, 1)
    m = skia.Matrix()
    m.setAll(float(a[0] - o[0]), float(b[0] - o[0]), float(o[0]), float(a[1] - o[1]), float(b[1] - o[1]), float(o[1]),
             0.0, 0.0, 1.0)
    sp = skia.Path(); path.transform(m, sp)
    land = 1 - conv_
    al = 0.26 * seg(d, R + 0.10, R + 0.40) * land
    if al <= 0.003:
        return []
    blur = (2.0 + 9.0 * (PAPER_D - dd) / 2800.0) * (0.4 + 0.6 * land)
    return [PlanePath(gp.offset(-1.0), sp, fill(INK, al, blur=blur), order=-8.0, fog=False)]


SLIP = 9.0


def items(d, t, mark, paths, cs):
    out = []
    ctr = 1.18
    if v7.on("s7sep", "PUNCH"):          # Iteration 4 experiment X2: the cut into S7 is a change of state
        ctr = 1.18 + 0.30 * (1 - seg(d, 0.916 + 0.30, 0.916 + 1.10, ease_io))
    img = ol.grade_red(__import__('cam8').sharpen_hero(__import__('cam8').hero_frame(*mark.HERO, mark.hero_st(t))), mono_tone=(0.95, 0.94, 0.91), contrast=ctr)
    rect = wl.cover_rect(640, 268, 1080, 1920, 0.56, 0.5)
    if v7.on("s7sep", "PUNCH"):
        # a hard punch-in on the cut (1.16x about the first blade's contact) that settles back to the full frame
        # on a damped spring over the first two strikes: the image is put under the blade, not continued
        z = 1.0 + 0.16 * (1 - min(1.0, spring(d, 0.916, 1.1, 0.9)))
        cxp, cyp = 760.0, 900.0
        rect = (cxp + (rect[0] - cxp) * z, cyp + (rect[1] - cyp) * z, rect[2] * z, rect[3] * z)
    hp = scr_plane(DH)
    k = DH / F
    cl = cuts()
    R = REL()
    outer, inner, mk, parts = regions()
    rng = np.random.default_rng(11)
    released = d >= R + 0.10
    # ---------------------------------------------------------------- the image, before the release
    if not released:
        kerfs = skia.Path()
        for i, (kind, v, nm, ts) in enumerate(cl):
            if d >= ts:
                kerfs = op(kerfs, kerf_band(kind, v, 2.2 + 2.0 * min(1.0, spring(d, ts, 3.0, 0.5))), U)
        base = skia.Path(); base.addRect(skia.Rect.MakeXYWH(*rect))
        base = op(base, kerfs, D_)
        # interior: the mark stays charged; the remnant dims just before the release (the mark appears lit inside)
        rem_dim = 0.62 * seg(d, R - 0.22, R - 0.06)
        ip = op(base, op(inner, mk, D_), I_)
        out.append(PlaneImage(hp, img, rect, clip=ip, order=0.2, fog=False, color_filter=dim_cf(rem_dim)))
        out.append(PlaneImage(hp, img, rect, clip=op(base, mk, I_), order=0.1, fog=False))
        for o in outer:
            ts = cl[o["i"]][3]
            if d >= ts:
                s = SLIP * spring(d, ts, 2.6, 0.45)
                pl = shifted(hp, o["n"][0] * s, o["n"][1] * s)
                kd = 0.48 * seg(d, ts, ts + 0.16) + 0.14 * seg(d, R - 0.22, R - 0.06)
            else:
                pl, kd = hp, 0.0
            out.append(PlaneImage(pl, img, rect, clip=op(o["path"], kerfs, D_) if d >= ts else o["path"], order=0.3,
                                  fog=False, color_filter=dim_cf(kd)))
    # ---------------------------------------------------------------- the release: everything but the mark falls
    if d >= R + 0.06:
        falling = [(o["path"], 0.62) for o in outer] + [(p, 0.62) for p in parts]
        for j, (p, kd) in enumerate(falling):
            b = p.computeTightBounds()
            c = np.array([min(max(b.centerX(), -200), 1280), min(max(b.centerY(), -200), 2120)])
            dist = math.hypot(c[0] - 430, c[1] - 860)
            tf = R + 0.06 + 0.16 * clamp01(dist / 1400) + 0.03 * rng.random()
            u = d - tf
            ax = rng.normal(size=3); ax[2] *= 0.3; ax /= np.linalg.norm(ax)
            w = math.radians(rng.uniform(10, 26)) * rng.choice([-1, 1])     # 2C: heavy paper, not confetti
            vx = (c[0] - 430) * 0.22; vz = rng.uniform(1800, 2600)           # it recedes: depth, not scatter
            if u <= 0:
                out.append(PlaneImage(hp, img, rect, clip=p, order=0.3, fog=False, color_filter=dim_cf(kd)))
                continue
            if u > 0.7:
                continue
            pl = falling_plane(c, u, k, vx, vz, ax, w, g=8000.0)
            a = 1 - seg(u, 0.18, 0.55)
            out.append(PlaneImage(pl, img, rect, clip=p, alpha=a, order=0.3, fog=False, color_filter=dim_cf(kd)))
    # ---------------------------------------------------------------- the four prints
    conv_ = seg(d, 3.28, 3.56, ease_io)
    for i, kk in enumerate("BDCA"):                        # the two that touch the spine move first
        if not released:
            break
        u = spring(d, R + 0.08 + 0.06 * i, 1.6, 0.55)
        dd = DH + (SHARDS[kk] - DH) * u
        pl = scr_plane(dd)
        th = 60.0 * min(1.0, u) * (1 - conv_)
        if v7.on("s7print", "ON"):
            out += print_shadow(pl, paths[kk], dd, d, R, conv_)
        if th > 0.5:
            out.append(Extruded(pl, paths[kk], th, {"img": img, "rect": rect}, SIDE * 0.9, order=-9.5, fog=False,
                                edge=((0.985, 0.975, 0.95), 2.4 * dd / F) if v7.on("s7print", "ON") else (INK, 1.4 * dd / F)))
        else:
            out.append(PlaneImage(pl, img, rect, clip=paths[kk], order=-9.5, fog=False))
        # each print turns to its own moment of the race
        fa = seg(d, R + 0.22 + 0.05 * i, R + 0.50 + 0.05 * i)
        if fa > 0:
            b_ = paths[kk].computeTightBounds()
            r_ = wl.cover_rect(640, 268, b_.width(), b_.height())
            import cam8
            fr = ol.grade_red(ol.frame(*cam8.footage(FOOT[kk][0], FOOT[kk][1], FOOT[kk][2], 0.8, d - R, 3.56 - R)))
            out.append(PlaneImage(pl, fr, (b_.left() + r_[0], b_.top() + r_[1], r_[2], r_[3]), clip=paths[kk], alpha=fa,
                                  order=-10.5, fog=False))
        # ink flows in from the spine side
        tfill = 2.90 + i * 0.12
        uf = seg(d, tfill, tfill + 0.22, ease_expo_out)
        if uf > 0:
            lo, hi = cs[kk]
            from_right = kk in "AB"
            cutc = (hi + 4 - (hi - lo + 8) * uf) if from_right else (lo - 4 + (hi - lo + 8) * uf)
            half = slant_region(cutc, 6000.0) if from_right else slant_region(-6000.0, cutc)
            out.append(PlanePath(pl, op(paths[kk], half, I_), fill(BLACK), order=-11, fog=False))
    # ---------------------------------------------------------------- the strike runs round the four outlines
    if R <= d < R + 0.55:
        u = seg(d, R + 0.01, R + 0.15, ease_expo_out)
        cool = seg(d, R + 0.15, R + 0.50)
        for kk in "ABCD":
            dd = DH + (SHARDS[kk] - DH) * spring(d, R + 0.08 + 0.06 * "BDCA".index(kk), 1.6, 0.55)
            pl = scr_plane(dd)
            pm = skia.PathMeasure(paths[kk], True)
            L = pm.getLength()
            seg_p = skia.Path()
            pm.getSegment(0, L * u, seg_p, True)
            col = RED * (1 - cool) + np.asarray(PAPER) * cool
            out.append(PlanePath(pl, seg_p, stroke(col, (7.0 - 4.0 * cool) * dd / F, 1.0 - 0.6 * cool, cap="round"),
                                 order=-12, fog=False))
            if cool < 0.6:
                out.append(PlanePath(pl, seg_p, stroke(HOT, 2.2 * dd / F, 0.9 * (1 - cool / 0.6), cap="round"),
                                     order=-12.5, fog=False))
    # ---------------------------------------------------------------- incisions (cooling) of the struck cuts
    for i, (kind, v, nm, ts) in enumerate(cl[:-1]):
        if not (ts <= d < min(ts + 0.45, R + 0.10)):
            continue
        cool = seg(d, ts + 0.05, ts + 0.42)
        th, an = line_state(kind, v)
        pts = hp.point(*line_pts2(th, an).T)
        col = RED * (1 - cool) + np.asarray(PAPER) * cool
        out.append(ribbon_on(hp, pts, 8 * (1 - cool) + 2.5 * cool, DH, col=col, alpha=1 - 0.7 * cool, order=-30))
    # ---------------------------------------------------------------- the blade
    th, an, lift, ci, uc = blade(d)
    if d >= 3.30:                                      # the spine contracts onto the mark (mark.py takes it at 3.56)
        _, _, (wx, wy, ww, wh), _, _ = logo()
        base = wy + wh + 2
        cc = conv()
        tgt_an = np.array([cc - base * T_SL, base])
        an = an + (tgt_an - an) * seg(d, 3.30, 3.56, ease_io)
    half = 1750.0
    if d >= 3.30:
        half = 1750.0 + (800.0 - 1750.0) * seg(d, 3.30, 3.56, ease_io)
    p2 = line_pts2(th, an, half)
    bp = scr_plane(DH - lift)
    pts = bp.point(*p2.T)
    out.append(ribbon_on(bp, pts, 12, DH - lift, order=-40))
    if lift > 2:                                       # its shadow on the image: the blade is above the surface
        sh = p2 + np.array([16.0, 22.0]) * (lift / LIFT)
        out.append(Ribbon(hp.point(*sh.T), 10 * k, INK, normals=(0, 0, 1), alpha=0.30 * (lift / LIFT), order=-20,
                          fog=False, blur=7 + 6 * lift / LIFT))
    if ci is not None and uc < 0.16 and lift < 2:     # contact: a flash runs the length of the cut
        u = clamp01(uc / 0.09)
        sgn = 1 if ci % 2 == 0 else -1
        s0 = -half + 2 * half * u
        ss = np.linspace(s0 - 260, s0 + 260, 7) * sgn
        dvec = np.array([math.cos(th), -math.sin(th)])
        hot = an[None, :] + ss[:, None] * dvec[None, :]
        out.append(ribbon_on(hp, hp.point(*hot.T), 4.5, DH, col=HOT, alpha=0.95 * (1 - seg(uc, 0.09, 0.16)), order=-41))
        out.append(Ribbon(pts, 46 * k, RED, normals=(0, 0, 1), alpha=0.32 * (1 - seg(uc, 0.0, 0.30)), order=-39,
                          fog=False, blur=10))
    return out
