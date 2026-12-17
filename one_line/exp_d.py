"""EXPERIMENT D — THE LOGO TRANSFORMATION.
The last racing shot fills the frame, split by the vertical red line. The line pivots to 62.2 degrees, the
slant of the logo's shards, and splits in two; the two lines sweep outwards and wipe the footage off the page,
leaving parallel copies of themselves behind: eight slanted lines on paper, flat. Then the camera moves and
reveals that they were never flat: each pair hangs at a different depth, on the plane of one shard. The camera
swings through them (the shards flash with footage), comes back to the one viewpoint from which they line up,
and the shards assemble and fill with ink. The eight lines converge into one, which turns level and lifts the
red wordmark into place on the music cut. A hairline, then ONE LINE."""
import os, math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (PAPER, INK, BLACK, RED, RULE, BEAT, SONG_DROP, ARCHIVO, PlanePath, PlaneImage, Plane, Ribbon,
                fill, stroke, path_poly, seg, ease_io, ease_expo_out, ease_expo_in, ease_expo_io, clamp01, render)
from wl import mono_on

NAME = "D_logo_transformation"
S0 = SONG_DROP + 22 * BEAT           # song 25.18
LOCK = 6 * BEAT                      # 3.663: the music cut (song 28.84)
DUR = 5.8
GRAIN = 0.016
F = 1000.0
T_SL = 1.0 / math.tan(math.radians(wl.SLANT))
LOGO_X, LOGO_W, LOGO_CY = 120.0, 840.0, 860.0


def scr_plane(d):
    """A frontal plane at depth d whose plane coordinates ARE screen design coordinates when the camera is
    at the origin looking down +z with focal F.  Anything drawn on it lines up from that one viewpoint."""
    k = d / F
    return Plane((-540 * k, -960 * k, d), (k, 0, 0), (0, k, 0))


D0 = 2200.0
P0 = scr_plane(D0)
SHARDS = {"A": 1500.0, "B": 2900.0, "C": 1750.0, "D": 3500.0}        # depth of each shard's plane
FOOT = {"A": (630.0, 636.0, 632.0), "B": (753.4, 754.6, 753.6), "C": (449.4, 450.0, 449.5), "D": (666.0, 674.0, 670.0)}
FLASH = {"A": 4.5, "B": 5.5, "C": 3.5, "D": 6.5}                      # in half-beats from 0: when each flashes


@functools.lru_cache(maxsize=1)
def logo():
    cont, asp = cx.logo_contours()
    y0 = LOGO_CY - LOGO_W * asp / 2
    paths = {k: cx.logo_path([k], LOGO_X, y0, LOGO_W) for k in "ABCDW"}
    cs = {}
    for k in "ABCD":
        p = np.vstack([poly for poly, _ in cont[k]]) * LOGO_W + np.array([LOGO_X, y0])
        c = p[:, 0] + p[:, 1] * T_SL
        cs[k] = (float(c.min()), float(c.max()))
    wb = paths["W"].computeTightBounds()
    return paths, cs, (wb.left(), wb.top(), wb.width(), wb.height()), y0, LOGO_W * asp


def line_pts(plane, c, v0=-400.0, v1=2400.0, n=12, angle_deg=None, pivot=None):
    """A slanted line of constant c (c = u + v cot(slant)) on a screen-plane, as 3D points."""
    vs = np.linspace(v0, v1, n)
    us = c - vs * T_SL
    return plane.point(us, vs)


# ------------------------------------------------------------------ timing
C_MID = 540 + 960 * T_SL                          # the vertical line, pivoted about the frame centre
T_PIV = (0.30, 0.52)
T_SWEEP = (0.55, 1.15)
T_ORB = (1.25, 3.35)


def sweep_c(t):
    """Two sweepers move out from the centre: left one to c = -300, right one to 2400."""
    u = seg(t, *T_SWEEP, ease_io)
    return C_MID + (-300 - C_MID) * u, C_MID + (2400 - C_MID) * u


def copies():
    """Each shard edge (8 lines): (shard, c, birth time = when its sweeper passes)."""
    _, cs, _, _, _ = logo()
    out = []
    for k, (lo, hi) in cs.items():
        for c in (lo, hi):
            if c < C_MID:
                u = (C_MID - c) / (C_MID + 300)
            else:
                u = (c - C_MID) / (2400 - C_MID)
            # invert ease_io numerically
            uu = np.linspace(0, 1, 400)
            tb = T_SWEEP[0] + (T_SWEEP[1] - T_SWEEP[0]) * float(np.interp(u, [ease_io(x) for x in uu], uu))
            out.append((k, c, tb))
    return out


C_CONV = None


def conv_c():
    _, cs, _, _, _ = logo()
    return cs["B"][1]


# ------------------------------------------------------------------ camera
_T = [0.0, T_ORB[0], 2.0, 2.7, T_ORB[1], DUR]
_YAW = PchipInterpolator(_T, [0, 0, -40, 26, 0, 0])
_PIT = PchipInterpolator(_T, [0, 0, 15, -10, 0, 0])
_DST = PchipInterpolator(_T, [D0, D0, 1350, 1750, D0, D0])
_ROL = PchipInterpolator(_T, [0, 0, -7, 5, 0, 0])


def camera(t):
    return wl.orbit(np.array([0.0, 0.0, D0]), float(_YAW(t)), float(_PIT(t)), float(_DST(t)), F, float(_ROL(t)))


# ------------------------------------------------------------------ frame
def ribbon_on(plane, pts, w_px, d, col=RED, alpha=1.0, order=0.0):
    return Ribbon(pts, w_px * d / F, col, normals=(0, 0, 1), alpha=alpha, order=order, fog=False)


def _frame(t, ctx=None):
    cam = camera(t)
    paths, cs, wrect, y0, lh = logo()
    items = []
    # a grid wall far behind: it is what gives the depth away when the camera moves
    gp = scr_plane(9000.0)
    g = skia.Path()
    for k in range(-12, 26):
        x = 72 + 78 * k
        g.moveTo(x, -900); g.lineTo(x, 2800)
    for k in range(-10, 30):
        y = 96 * k
        g.moveTo(-900, y); g.lineTo(2000, y)
    items.append(PlanePath(gp, g, stroke(RULE, 1.6, 0.55 * seg(t, 0.9, 1.4)), bounds=(-900, -900, 2900, 3700), order=0))

    # 1. the footage, wiped off by the two sweepers
    if t < T_SWEEP[1] + 0.05:
        fp = scr_plane(8000.0)
        img = ol.grade_red(ol.frame(488.0, 490.6, min(490.55, 489.9 + t * 0.7)), mono_tone=(0.95, 0.94, 0.91), contrast=1.18)
        cl, cr = sweep_c(t) if t >= T_SWEEP[0] else (C_MID, C_MID)
        reg = skia.Path()
        if t < T_SWEEP[0]:
            reg.addRect(skia.Rect.MakeLTRB(-50, -50, 1130, 1970))
        else:
            for a, b in [(-3000, cl), (cr, 5000)]:
                reg.addPoly([skia.Point(a + 100 * T_SL, -100), skia.Point(b + 100 * T_SL, -100),
                             skia.Point(b - 2050 * T_SL, 2050), skia.Point(a - 2050 * T_SL, 2050)], True)
        items.append(PlaneImage(fp, img, wl.cover_rect(640, 268, 1080, 1920, 0.56, 0.5), clip=reg, order=0, fog=False))
    # 2. the line: vertical -> pivots to the slant -> splits into two sweepers
    if t < T_SWEEP[1]:
        if t < T_PIV[1]:
            a = 90.0 + (wl.SLANT - 90.0) * seg(t, *T_PIV, ease_expo_out)          # degrees from horizontal
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            vs = np.linspace(-1500, 1500, 9)
            pts = P0.point(540 + vs * ca, 960 - vs * sa)
            items.append(ribbon_on(P0, pts, 12, D0, order=-50))
        else:
            for c in sweep_c(t) if t >= T_SWEEP[0] else (C_MID,):
                items.append(ribbon_on(P0, line_pts(P0, c), 12, D0, order=-50))
    # 3. the copies, the shards
    conv = seg(t, 3.36, 3.56, ease_expo_in)
    for k, c, tb in copies():
        if t < tb or t > 3.58:
            continue
        d = SHARDS[k]
        pl = scr_plane(d)
        cc = c + (conv_c() - c) * conv
        grow = ease_expo_out((t - tb) / 0.12)
        items.append(ribbon_on(pl, line_pts(pl, cc), 12 * (0.4 + 0.6 * grow), d, order=-30))
    for i, k in enumerate("ABCD"):
        d = SHARDS[k]
        pl = scr_plane(d)
        outline_a = seg(t, 1.3, 1.6) * (1 - seg(t, 3.3, 3.5))
        if outline_a > 0:
            items.append(PlanePath(pl, paths[k], stroke(INK, 1.6 * d / F, 0.8 * outline_a), order=-10))
        # flash of footage inside the shard
        tf = FLASH[k] * BEAT / 2
        fa = clamp01(1 - abs(t - tf - 0.06) / 0.16) if T_ORB[0] < t < T_ORB[1] else 0.0
        if fa > 0:
            b = paths[k].computeTightBounds()
            r = wl.cover_rect(640, 268, b.width(), b.height())
            fr = ol.grade_red(ol.frame(*FOOT[k][:2], FOOT[k][2] + t * 0.8))
            items.append(PlaneImage(pl, fr, (b.left() + r[0], b.top() + r[1], r[2], r[3]), clip=paths[k], alpha=fa, order=-12, fog=False))
        # ink fill: wiped along the slant, staggered on sixteenths
        tfill = 2.95 + i * BEAT / 4
        u = seg(t, tfill, tfill + 0.26, ease_expo_out)
        if u > 0:
            lo, hi = cs[k]
            cut = lo - 4 + (hi - lo + 8) * u
            half = skia.Path()
            half.addPoly([skia.Point(-3000 - (-200) * T_SL, -200), skia.Point(cut + 200 * T_SL, -200),
                          skia.Point(cut - 2200 * T_SL, 2200), skia.Point(-3000 - 2200 * T_SL, 2200)], True)
            sp = skia.Op(paths[k], half, skia.PathOp.kIntersect_PathOp) or skia.Path()
            items.append(PlanePath(pl, sp, fill(BLACK), order=-11))
    # 4. one line: turns level under the wordmark, lifts it on the cut, becomes the hairline
    wx, wy, ww, wh = wrect
    base = wy + wh + 2
    if 3.56 <= t:
        rot = seg(t, 3.56, LOCK - 0.01, ease_expo_out)
        a = wl.SLANT * (1 - rot)
        px = (conv_c() - base * T_SL) * (1 - rot) + (wx + ww / 2) * rot
        L = 1600 * (1 - rot) + (ww + 40) * rot
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        lift = seg(t, LOCK, LOCK + 0.12, ease_expo_out) * (1 - seg(t, LOCK + 0.16, LOCK + 0.42, ease_expo_io)) * (wh + 6)
        drop = seg(t, LOCK + 0.16, LOCK + 0.42, ease_io) * (y0 + lh + 70 - base)
        ylin = base - lift + drop
        widen = seg(t, LOCK + 0.42, LOCK + 1.1, ease_io)
        half_w = (L / 2) * (1 - widen) + 0.5 * (LOGO_W + 40) * widen
        cxl = px * (1 - widen) + (LOGO_X + LOGO_W / 2) * widen
        thick = 12 * (1 - widen) + 3 * widen
        vs = np.linspace(-half_w, half_w, 7)
        pts = P0.point(cxl + vs * ca, ylin - vs * sa)
        items.append(ribbon_on(P0, pts, thick, D0, order=-60))
        if t >= LOCK:
            rev = skia.Path(); rev.addRect(skia.Rect.MakeLTRB(wx - 20, min(base - lift, wy + wh + 10), wx + ww + 20, wy + wh + 10))
            wp = skia.Op(paths["W"], rev, skia.PathOp.kIntersect_PathOp) or skia.Path()
            if t > LOCK + 0.12:
                wp = paths["W"]
            items.append(PlanePath(P0, wp, fill(RED), order=-55))
    # 5. ONE LINE.
    if t > LOCK + 0.9:
        it, _ = wl.set_type(P0, "ONE LINE.", LOGO_X, y0 + lh + 70 + 92, 86, INK, 900, 62,
                            tracking=0.04 * (1 - ease_expo_out((t - LOCK - 0.9) / 0.8)), order=-56)
        items.append(it)
        items.append(mono_on(P0, "A SPECULATIVE FILM", LOGO_X + LOGO_W, y0 + lh + 70 + 40, 22, INK, 0.7,
                             anchor=(1, 0), chars=(t - LOCK - 1.1) * 40, order=-56))
    # measurement of the slant while the lines are flat
    if 0.55 < t < 1.25:
        a_ = seg(t, 0.6, 0.75)
        arc = skia.Path(); r = 120.0
        arc.addArc(skia.Rect.MakeLTRB(540 - r, 960 - r, 540 + r, 960 + r), -wl.SLANT * a_, wl.SLANT * a_)
        arc.moveTo(540, 960); arc.lineTo(540 + 170, 960)
        items.append(PlanePath(P0, arc, stroke(INK, 2.0, 1 - seg(t, 1.1, 1.25)), order=-40))
        items.append(mono_on(P0, "62.2°  THE SLANT OF THE MARK", 540 + 135, 960 - 70, 22, INK, 1 - seg(t, 1.1, 1.25),
                             chars=(t - 0.62) * 50, order=-40))
    return render(cam, items, PAPER, fog=None)


def frame(t, ctx=None):
    n = 7 if (T_ORB[0] < t < T_ORB[1] + 0.1 or 0.25 < t < 1.2 or 3.3 < t < LOCK + 0.5) else 3
    return ol.mblur(_frame, t, n=n, shutter=0.5 / 30)


# ------------------------------------------------------------------ sound
def sound(path):
    s = cx.Sound(DUR, S0)
    A = cx.A
    s.eng(0.0, 489.9, 0.6, -15)
    s.fx(T_PIV[0], A.tick(0.07, seed=400), -9)                        # the pivot
    s.fx(T_PIV[0] + 0.02, A.ping(0.6, f=2093, seed=401), -18)
    s.fx(T_SWEEP[0] - 0.02, A.whoosh(0.62, seed=402, pan_from=0.0, pan_to=0.0), -13)
    for i, (k, c, tb) in enumerate(sorted(copies(), key=lambda r: r[2])):  # each copy is left behind: a click
        s.fx(tb, A.tick(0.04, seed=410 + i), -17)
    s.fx(T_ORB[0], A.whoosh(1.0, seed=420, pan_from=-0.6, pan_to=0.7), -13)  # the camera swings through the lines
    s.fx(2.05, A.whoosh(0.8, seed=421, pan_from=0.7, pan_to=-0.4), -15)
    for k in "ABCD":
        s.fx(FLASH[k] * BEAT / 2, A.shutter(seed=430 + ord(k)), -15)
    for i in range(4):
        s.fx(2.95 + i * BEAT / 4, A.tick(0.06, seed=440 + i), -12)
        s.fx(2.95 + i * BEAT / 4, A.ping(0.3, f=1175 * (1 + i * 0.12), seed=450 + i), -25)
    s.fx(LOCK - 1.4, A.riser(1.4, seed=460), -11)
    s.fx(LOCK - 0.5, A.reverse_impact(0.5, seed=461), -10)
    s.fx(LOCK, A.sub_impact(2.0, seed=462), -2)
    s.fx(LOCK, A.crack(0.3, seed=463), -12)
    s.fx(LOCK + 0.01, A.ping(2.0, f=1760, seed=464), -16)
    s.fx(LOCK + 0.9, A.tick(0.05, seed=465), -18)
    # the audible line on the sweep and the convergence
    tt = np.arange(0, DUR, 1 / 60)
    v = np.zeros_like(tt)
    v += np.array([seg(x, T_SWEEP[0], T_SWEEP[0] + 0.08) * (1 - seg(x, T_SWEEP[1] - 0.25, T_SWEEP[1])) for x in tt])
    v += np.array([seg(x, 3.36, 3.45) * (1 - seg(x, LOCK - 0.05, LOCK)) for x in tt]) * 0.8
    v += np.array([0.35 * seg(x, LOCK + 0.42, LOCK + 0.5) * (1 - seg(x, LOCK + 1.0, LOCK + 1.1)) for x in tt])
    s.fx(0.0, ol.line_tone(DUR, lambda x: float(np.interp(x, tt, v)), lambda x: 0.0, grit=0.6), -15)

    def env(x):
        return np.where(x < LOCK, 1.0, np.clip(1 - (x - LOCK) / 0.012, 0, 1))
    return s.write(path, music_env=env)
