"""S5 THE WORD, S6 THE COUNTER — the typographic world, built in its own local coordinates (experiment C's), placed
just behind the corridor's exit window. The camera crests the window; the line goes over its top, falls to the floor
and underlines THROTTLE; the letters stand; swoop, track, bank, and through the counter of the O into the next shot."""
import math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (BLACK, RED, ARCHIVO, PlanePath, PlaneImage, LinePath, Plane, Extruded, line_items, fill, stroke,
                path_poly, seg, ease_io, ease_expo_out, clamp01, render, Cam)
from wl import mono_on
import exp_c
from exp_c import XO, YO, ZF, LY, CY, CLIPS, DEPTH, SIDE, PAPER_ON_BLACK, WORD
from tl import SEAM_45, SEAM_56, SEAM_67, PORTAL
import corridor as co
import page7, corridor_frame, crest7, light7
from comp7 import spring, trim

T_Z = co.END_C[2] + 200.0
T_X = co.END_C[0] + 525.0
WINDOW = Plane((-200.0, -co.EXIT_H, 1065.0), (0, 0, -1), (0, 1, 0))     # the exit window, in local coordinates
FINAL = (488.0, 490.6)


def to_local(p):
    p = np.asarray(p, float)
    return np.array([p[2] - T_Z, p[1], -(p[0] - T_X)])


def final_st(t):
    return 486.03 + 0.7 * (t - 13.255)


T_UP = [14.042, 14.347, 14.652, 14.805, 14.957, 15.110, 15.263, 15.415]
PAPER_FACES = (0, 2, 4, 6)                 # T R T L stay paper; H O T E carry footage
T_HINGE = [0.55, 0.5, 0.42, 0.42, 0.42, 0.42, 0.42, 0.42]


# S7: each letter stands on its own spring (heavy T/O slower and damped, light letters snappier, overshoot past
# vertical then settle) instead of one shared expo curve
T_SPRING = [(1.25, 0.62), (1.7, 0.42), (1.9, 0.38), (1.35, 0.55), (1.6, 0.45), (2.0, 0.36), (1.8, 0.40), (2.2, 0.34)]


def letter_plane(i, t):
    fr, z = T_SPRING[i]
    th = 90.0 * spring(t, T_UP[i], fr, z)
    return wl.hinge_plane(0.0, th), th


# S7: before the word stands, it is drawn: outlines stroke on letter by letter, then the fill sweeps the word
# from the line's side; the type's construction (baseline, cap line, advances) is ruled on the floor as a plan
T_OUT = 12.86
T_FILL = (13.02, 13.78)
WORD_X1 = 6900.0
CAP = 1032.0


def fill_front(t):
    return -200 + (WORD_X1 + 400) * seg(t, *T_FILL, ease_io)


def plan_items(t, gl):
    items = []
    u = seg(t, T_OUT - 0.1, T_OUT + 0.5, ease_expo_out)
    a = 0.75 - 0.4 * seg(t, 14.0, 15.0)
    if u <= 0 or a <= 0:
        return items
    x0, x1 = -500.0, WORD_X1 + 500
    rules = skia.Path()
    for y in (0.0, -CAP, 150.0):
        rules.moveTo(x0, y); rules.lineTo(x0 + (x1 - x0) * u, y)
    items.append(page7.FloorPath(wl.PAGE, rules, stroke(PAPER_ON_BLACK, 5.0, a), order=0))
    adv = skia.Path()
    for i, (ch, path, x, aw) in enumerate(gl):
        v = seg(t, T_OUT + 0.05 * i, T_OUT + 0.05 * i + 0.3, ease_expo_out)
        if v > 0:
            adv.moveTo(x, -CAP - 120); adv.lineTo(x, -CAP - 120 + (CAP + 520) * v)
    items.append(page7.FloorPath(wl.PAGE, adv, stroke(PAPER_ON_BLACK, 4.0, a * 0.8), order=0))
    items.append(mono_on(wl.PAGE, "CAP 1032", x0, -CAP - 110, 64, PAPER_ON_BLACK, a, chars=(t - T_OUT) * 40, order=1))
    items.append(mono_on(wl.PAGE, "BASELINE 0", x0, -110, 64, PAPER_ON_BLACK, a, chars=(t - T_OUT - 0.1) * 40, order=1))
    return [it for it in items if it is not None]


def flat_letter_items(i, path, t):
    """The letter while it lies on the floor: outline drawn on, then filled by the sweeping front."""
    items = []
    u = seg(t, T_OUT + 0.06 * i, T_OUT + 0.06 * i + 0.5, ease_io)
    if u <= 0:
        return items
    xf = fill_front(t)
    b_ = path.computeTightBounds()
    if xf > b_.left():
        for w_, al in ((0.0, 1.0), (140.0, 0.45)):
            cl = skia.Path(); cl.addRect(skia.Rect.MakeLTRB(-1e4, -3000, xf - w_ if w_ == 0 else xf, 3000))
            if w_:
                cl = skia.Path(); cl.addRect(skia.Rect.MakeLTRB(xf - w_, -3000, xf, 3000))
            else:
                cl = skia.Path(); cl.addRect(skia.Rect.MakeLTRB(-1e4, -3000, xf - 140.0, 3000))
            fp = skia.Op(path, cl, skia.PathOp.kIntersect_PathOp) or skia.Path()
            items.append(PlanePath(wl.PAGE, fp, fill(PAPER_ON_BLACK, al), order=50))
    if u < 1 or xf < b_.right() + 200:
        items.append(PlanePath(wl.PAGE, trim(path, 0.0, u), stroke(PAPER_ON_BLACK, 10.0), order=49,
                               bounds=(b_.left() - 10, b_.top() - 10, b_.width() + 20, b_.height() + 20)))
    return items


# ------------------------------------------------------------------ the line, from the window's top onwards
def _fillet(P, r=26.0, n=5):
    """Round a polyline's corners (radius r): right angles that stay crisp but do not pinch the ribbon."""
    P = np.asarray(P, float)
    out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = a - b, c - b
        lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        rr = min(r, 0.45 * lu, 0.45 * lv)
        if rr < 1:
            out.append(b); continue
        p0, p1 = b + u / lu * rr, b + v / lv * rr
        for k in np.linspace(0, 1, n):
            out.append((1 - k) ** 2 * p0 + 2 * k * (1 - k) * b + k * k * p1)
    out.append(P[-1])
    return np.array(out)


def _densify(P, step=40.0):
    P = np.asarray(P, float)
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        m = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k for k in np.linspace(0, 1, m + 1)[1:]]
    return np.array(out)


def _relief_key(t):
    if crest7.relief() == "ARC":
        return ("ARC",)
    tt = max(t, crest7.T0) if t is not None else 20.0
    return (crest7.relief(),) + tuple(round(crest7.push(i, tt), 0) for i in range(7))


def geometry(t=None):
    return _geometry(_relief_key(t))


@functools.lru_cache(maxsize=256)
def _geometry(key):
    climb = np.array([(-202.0, -h, 525.0) for h in np.linspace(3, co.EXIT_H - 40, 50)])
    H = co.EXIT_H
    if key[0] == "ARC":
        over = ol.catmull(np.array([(-202, -H + 40, 525), (-200, -H - 30, 520), (-140, -H + 160, 440),
                                    (60, -700, 80), (420, -8, -150), (900, 0, -150)], float), 22)
        x_ul = 930.0
    else:
        ps = key[1:]
        hs = H / 7
        X = [-200.0 + p + 8.0 for p in ps]                    # just behind each slat's face, on its centreline
        zc, zl = 525.0, -150.0                               # the slats' centreline; the underline's line
        pts = [(-202, -H + 40, zc), (-202, -H, zc), (X[0], -H, zc)]
        if key[0] == "STAIR":
            for i in range(7):
                pts.append((X[i], -H + (i + 1) * hs, zc))        # riser
                if i < 6:
                    pts.append((X[i + 1], -H + (i + 1) * hs, zc))  # tread: the depth transition, a right angle
        else:                                                 # FRAME: roofline, one plumb drop
            pts += [(X[6], -H, zc), (X[6], 0.0, zc)]
        # on the floor it threads the gap between the T and the H (x 810..916), then turns onto the underline
        pts += [(X[6], 0.0, zl)]
        x_ul = X[6] + 140.0
        pts.append((x_ul, 0.0, zl))
        over = _densify(_fillet(np.array(pts, float)), 30.0)
    ul = np.array([(x, 0.0, -150.0) for x in np.linspace(x_ul, XO - 1300, 40)])
    loop = ol.catmull(np.array([(XO - 1300, 0, -150), (XO - 700, 0, -190), (XO - 260, -10, -700), (XO + 120, -60, -1150),
                                (XO + 40, LY * 0.55, -700), (XO, LY, -260), (XO, LY, 0.0), (XO, LY, DEPTH + 200),
                                (XO, LY, ZF - 2.0)], float), 28)
    lp = LinePath(np.vstack([climb, over[1:], ul[1:], loop[1:]]), step=4.0)
    s_climb = float(np.linalg.norm(climb[-1] - climb[0]))
    s_ul = float(lp.s[np.argmin(np.linalg.norm(lp.pts - np.array([XO - 1300, 0, -150]), axis=1))])
    return lp, s_climb, s_ul


def head_s(t):
    lp, s_climb, s_ul = geometry(t)
    s = s_climb + (s_ul - s_climb) * seg(t, SEAM_45 - 0.02, 13.95, ease_expo_out)
    return s + (lp.length - s_ul) * seg(t, 15.6, 17.7, ease_io)


# ------------------------------------------------------------------ camera
@functools.lru_cache(maxsize=1)
def _keys():
    c0 = co.camera(SEAM_45)
    p0 = to_local(c0.pos)
    g0 = to_local(co.EXIT.point(co.EXIT_W / 2, co.EXIT_H / 2))
    T = [SEAM_45, 13.10, 13.65, 13.90, 15.15, 16.10, 16.80, 17.40, 17.70, SEAM_67 + 0.1]
    POS = np.array([p0, (-250, -2500, 450), (2550, -4700, 380), (3050, -4500, 380), (-700, -330, -950),
                    (XO - 1350, -300, -820), (XO - 120, CY - 140, -1600), (XO, CY, -250), (XO, CY, 450), (XO, CY, 700)], float)
    TGT = np.array([g0, (1500, -300, 450), (3700, 0, 440), (4200, 0, 440), (1200, -420, -300), (XO + 300, -420, -200),
                    (XO, CY, 0), (XO, CY, 1200), (XO, CY, ZF), (XO, CY, ZF)], float)
    ROLL = [c0.roll, -6, -14, -14, 4, 3, -11, -2, 0, 0]
    F = [c0.f_design, 900, 1000, 1000, 820, 820, 900, 760, 900, 1000]
    return (PchipInterpolator(T, POS, axis=0), PchipInterpolator(T, TGT, axis=0), PchipInterpolator(T, ROLL),
            PchipInterpolator(T, F))


_RT = []


def cine7_warp(t):
    return __import__("cine7").warp(t)


def _p2tau(t):
    """Iteration 2C's key time for path time t (the ease out of the corridor's resting pose)."""
    L = 13.10 - SEAM_45
    if t < 13.10:
        x = max(0.0, t - SEAM_45) / L
        return SEAM_45 + L * x * x * (2 - x)
    return t


# ------------------------------------------------------------------ Iteration 4 experiment X1 (S7V "thr=RAMP")
# THROTTLE 13.90-17.40: the same camera path, re-timed on the reel clock: a whip along the standing letters, a near
# stop at the O (the footage in the counter gets a moment of stillness), then a push into the counter.  End points
# and end speeds are unchanged (the profile integrates to the original 3.5 s), so the hand-offs either side are kept.
_RAMP = []


def thr_ramp(t):
    import v7
    if not v7.on("thr", "RAMP") or not (13.90 < t < 17.40):
        return t
    if not _RAMP:
        K = [(13.90, 1.0), (14.30, 1.12), (14.90, 1.32), (15.55, 1.32), (16.00, 0.50), (16.30, 0.26), (16.62, 0.42),
             (17.02, 1.30), (17.40, 1.0)]
        f = PchipInterpolator(*zip(*K))
        tt = np.linspace(13.90, 17.40, 3501)
        v = f(tt)
        cum = np.concatenate([[0], np.cumsum(0.5 * (v[1:] + v[:-1]) * np.diff(tt))])
        _RAMP.append((tt, 13.90 + 3.50 * cum / cum[-1]))
    tt, tau = _RAMP[0]
    return float(np.interp(t, tt, tau))


# Iteration 4 experiment X5 (S7V "cnt=SETTLE"): the move through the counter arrives instead of creeping: the last
# 1.6 s of the path (the slow 450 -> 700 approach to the hero) is taken in 0.55 s, leaving the speed it entered with,
# and the camera then holds still while the footage plays on in slow motion: a breath of stillness before S7.
CNT_A, CNT_B = 17.40, 17.95


def cnt_settle(t):
    import v7
    if not v7.on("cnt", "SETTLE") or t <= CNT_A:
        return t
    L = SEAM_67 + 0.1 - CNT_A
    u = min(1.0, (t - CNT_A) / (CNT_B - CNT_A))
    m0 = (CNT_B - CNT_A) / L                      # leaves 17.40 at the path's own speed (path-s per reel-s = 1)
    h = (-2 * u ** 3 + 3 * u ** 2) + m0 * (u ** 3 - 2 * u ** 2 + u)
    return CNT_A + L * h


def camera(t):
    t = cnt_settle(thr_ramp(t))
    t0 = t
    ip, it, ir, if_ = _keys()
    import cam8
    RA = 13.05                                        # reel time the re-timed move takes over (after the staircase)
    if cam8.on() and cam8.unwarp(t) >= RA and t < 13.90:
        # Phase 3: the move out of TIME RELIEF re-timed by arc length on the reel clock (one hump, no zigzag);
        # before RA the Iteration 2C timing (the glide past the staircase) is kept exactly.
        if not _RT:
            ta = _p2tau(cine7_warp(RA))
            h = 1e-3
            v0 = np.linalg.norm(ip(_p2tau(cine7_warp(RA + h))) - ip(ta)) / h
            _RT.append(cam8.ArcRetime(ip, ta, 13.90, RA, 13.90, v0=v0))
        tau = _RT[0](cam8.unwarp(t))
        g = __import__("cine7").crest_glide(t0)
        return Cam.look(ip(tau) + np.array([0.0, 0.0, -g]), it(tau), float(ir(tau)), float(if_(tau)))
    L = 13.10 - SEAM_45                     # leave the corridor's resting pose with zero velocity
    if t < 13.10:
        x = max(0.0, t - SEAM_45) / L
        t = SEAM_45 + L * x * x * (2 - x)
    import cine7                                      # It2B: the same glide as the corridor side, in local axes
    g = cine7.crest_glide(t0)
    return Cam.look(ip(t) + np.array([0.0, 0.0, -g]), it(t), float(ir(t)), float(if_(t)))



# ------------------------------------------------------------------ Iteration 5 premium experiments (S7V keys)
# P1 "stage=LIT": THROTTLE is staged like a product shot: a pool of warm light comes up on the black floor as the word
#   stands, and a low key light behind the word throws long, softening shadows toward the lens; the light swings
#   slowly while the camera tracks, so the shadows rake across the floor.  It goes down as the camera enters the O.
# P2 "lline=ON": the red line is a light source: it throws red light on the floor around its head and on the lower
#   faces of the letters it passes.
def _key_light(t):
    a = math.radians(-128.0 + 26.0 * seg(t, 14.0, 17.2, ease_io))      # azimuth in the floor plane (x, z)
    return np.array([math.cos(a), 0.62, math.sin(a)])


def _radial_paint(cx_, cy_, r, col, a0, stops=(0.0, 0.55, 1.0), alphas=(1.0, 0.45, 0.0)):
    cols = [skia.Color4f(*map(float, col), float(a0 * k)).toColor() for k in alphas]
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(skia.Point(float(cx_), float(cy_)), float(r), cols, list(stops)))
    return p


def _rect(x0, y0, x1, y1):
    q = skia.Path(); q.addRect(skia.Rect.MakeLTRB(x0, y0, x1, y1)); return q


def stage_items(t, gl):
    import sky7
    out = []
    up = seg(t, 13.95, 14.75, ease_io) * (1 - seg(t, 16.75, 17.25, ease_io))
    if up <= 0:
        return out
    # the pool: a wide ellipse of warm light on the floor, centred on the word, brighter just in front of it
    pool = _radial_paint(3300.0, 700.0, 4300.0, (0.52, 0.50, 0.47), 0.85 * up, stops=(0.0, 0.62, 0.80, 1.0), alphas=(1.0, 0.72, 0.22, 0.0))
    m = skia.Matrix(); m.setScale(1.0, 0.42, 3300.0, 700.0)
    pool.setShader(pool.getShader().makeWithLocalMatrix(m))
    out.append(page7.FloorPath(wl.PAGE, _rect(-4000, -4000, 11000, 6000), pool, order=0))
    L = _key_light(t)
    for i, (ch, path, x, aw) in enumerate(gl):
        pl, th = letter_plane(i, t)
        if th < 2:
            continue
        mtx = sky7.shadow_matrix(pl, L)
        sp = skia.Path(); path.transform(mtx, sp)
        b = path.computeTightBounds()
        base = mtx.mapXY(b.centerX(), b.bottom()); tip = mtx.mapXY(b.centerX(), b.top())
        paint = skia.Paint(AntiAlias=True)
        paint.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(base.x(), base.y()), skia.Point(tip.x(), tip.y())],
            [skia.Color4f(0.0, 0.0, 0.0, float(0.92 * up)).toColor(), skia.Color4f(0.0, 0.0, 0.0, 0.0).toColor()]))
        paint.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 7.0))
        out.append(sky7.ShadowPath(wl.PAGE, sp, paint, order=0))
        # contact: a tight dark line where the letter meets the lit floor
        cp = _rect(b.left() - 10, -18, b.right() + 10, 46)
        out.append(sky7.ShadowPath(wl.PAGE, skia.Op(cp, _rect(-1e5, -1e5, 1e5, 1e5), skia.PathOp.kIntersect_PathOp),
                                   fill((0, 0, 0), 0.55 * up * min(1.0, th / 90.0), blur=8.0), order=0))
    return out


def line_light_items(t, gl, lp, sh):
    out = []
    if t < 13.9:
        return out
    hx, hy, hz = lp.at(sh)
    a = 1 - seg(t, 17.0, 17.4)
    if a <= 0:
        return out
    out.append(page7.FloorPath(wl.PAGE, _rect(hx - 1400, -hz - 1400, hx + 1400, -hz + 1400),
                               _radial_paint(hx, -hz, 1100.0, (0.85, 0.05, 0.20), 0.30 * a), order=0))
    if hz < 900 and hy > -300:                      # the head runs on the floor in front of the word
        for i, (ch, path, x, aw) in enumerate(gl):
            pl, th = letter_plane(i, t)
            b = path.computeTightBounds()
            if th < 20 or b.right() < hx - 1500 or b.left() > hx + 1500:
                continue
            k = clamp01(1 - (abs(hz) - 150) / 900.0) * a
            out.append(PlanePath(pl.offset(-1.0), path, _radial_paint(hx, 0.0, 950.0, (0.95, 0.10, 0.25), 0.30 * k),
                                 order=-0.7))
    return out

# ------------------------------------------------------------------ scene
def _frame(t):
    cam = camera(t)
    w = seg(t, SEAM_45, 13.5)
    fog = (BLACK, 3400 + 1800 * w, 700 + 800 * w)
    items = page7.floorize(wl.grid_items(alpha=1.0 - seg(t, 18.15, SEAM_67 - 0.03), width=1.6,
                                         col=np.array([0.15, 0.15, 0.145]), x0=-6000, x1=12000, y0=-6000, y1=6000))
    # the exit window, still playing its two moments
    if t < 15.5:
        if crest7.mode() in ("A", "B", "B2", "C") and t >= crest7.T0:
            items += crest7.crest_items(WINDOW, t, cam)
        else:
            items += co.exit_items(WINDOW, t, split=True)
    gl, _ = exp_c.glyphs()
    import v7
    if v7.on("stage", "LIT"):
        items = items[:0] + stage_items(t, gl) + items     # the pool under the grid rules; shadows over them
    items += plan_items(t, gl)
    for i, (ch, path, x, a) in enumerate(gl):
        pl, th = letter_plane(i, t)
        b_ = path.computeTightBounds()
        a_, z_, st0 = CLIPS[i]
        import cam8
        a_, z_, st = cam8.footage(a_, z_, st0, 0.9, t - T_UP[i], SEAM_67 - T_UP[i])            # Phase 3C: no freeze
        k = seg(t, T_UP[i] + 0.1, T_UP[i] + 0.55)
        paper_face = i in PAPER_FACES          # alternate letters keep their paper faces: the word stays legible
        if paper_face:
            k = 0.0
        if th < 0.5:
            items += flat_letter_items(i, path, t)
        else:
            # the footprint stays on the floor plan
            items.append(page7.FloorPath(wl.PAGE, path, stroke(PAPER_ON_BLACK, 5.0, 0.45 * (1 - seg(t, 16.0, 17.0))),
                                         order=0))
            rect = wl.cover_rect(640, 268, b_.width(), b_.height())
            rect = (b_.left() + rect[0], b_.top() + rect[1], rect[2], rect[3])
            face = {"img": exp_c.grade(ol.frame(a_, z_, st)), "rect": rect}
            edge = (PAPER_ON_BLACK, 2.2) if (i != 3 or t < 17.2) else None
            items.append(Extruded(pl, path, DEPTH * math.sin(math.radians(th)), face, SIDE, edge=edge, order=0))
            if k < 1:
                items.append(PlanePath(pl.offset(-0.5), path, fill(PAPER_ON_BLACK, 1 - k), order=-0.5))
        lab = f"{i + 1:02d} {ch}" if paper_face else f"{i + 1:02d} {ch}  SRC {ol.tc(st)}"
        items.append(mono_on(wl.PAGE, lab, x + 20, 230, 26, PAPER_ON_BLACK, 0.8,
                             chars=(t - 13.6 - i * 0.05) * 50, order=40))
    items.append(mono_on(wl.PAGE, "C / TYPOGRAPHIC", 0, 330, 26, PAPER_ON_BLACK, 0.55, chars=(t - 13.5) * 50, order=40))
    # the next shot, waiting behind the O
    fw, fh = 1080.0 * 1.3, 1920.0 * 1.3
    fpl = Plane((XO - fw / 2, CY - fh / 2, ZF), (1, 0, 0), (0, 1, 0))
    if t > 16.2:
        img = exp_c.grade(__import__('cam8').sharpen_hero(__import__('cam8').hero_frame(*FINAL, final_st(t))))
        items.append(PlaneImage(fpl, img, wl.cover_rect(640, 268, fw, fh, 0.56, 0.5),
                                clip=path_poly(ol.rect_poly(0, 0, fw, fh)), order=5))
    # the line
    lp, s_climb, s_ul = geometry(t)
    sh = head_s(t)
    climb_here = not crest7.line_on_steps(t)          # It2B: in B2 the climb lives on the steps and leaves with them
    if climb_here:
        items += line_items(lp, 0.0, s_climb, 12.0, RED, normals=(1, 0, 0), chunk=400.0, order=-4)
    items += line_items(lp, s_climb - 1, sh, 14.0, RED, normals=None, chunk=220.0, order=-6)
    items += light7.core_items(lp, s_climb - 1, sh, 14.0, None, -6)
    if climb_here:
        items += light7.core_items(lp, 0.0, s_climb, 12.0, (1, 0, 0), -4, chunk=400.0)
    items += line_items(lp, s_climb - 1, sh, 34.0, RED, normals=None, chunk=220.0, order=-5, alpha=0.25, blur=12)
    if v7.on("lline", "ON"):
        items += line_light_items(t, gl, lp, sh)
    return light7.bloom(corridor_frame.render_black(cam, items, fog=fog, strength=0.34), 0.7)


def frame(t):
    if crest7.mode() in ("A", "B", "B2", "C") and SEAM_45 < t < 13.25:     # the crest: dense samples, short shutter
        return ol.mblur(_frame, t, n=14, shutter=0.35 / 30)
    if 17.2 < t < 17.65:
        n = 12
    elif t < 13.75 or 14.0 < t < 15.4 or 16.5 < t < 18.0:
        n = 8
    else:
        n = 4
    return ol.mblur(_frame, t, n=n, shutter=0.5 / 30)
