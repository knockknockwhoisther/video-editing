"""S7 THE MARK, S8 THE LOCK — experiment D, re-timed into the film.
D's clock (delta) is kept beat-locked to the music: delta = t - SEAM_67 + BEAT, so D's music cut (delta 3.663)
lands exactly on reel LOCK = 21.978.  C hands over the hero shot filling the frame (the same crop, the same
source time) and the line already running up from the bottom to the counter's height; here it completes the
vertical, pivots to the slant of the mark, sweeps the footage off to reveal the paper, leaves the shard edges
behind, orbits, assembles, converges, and lifts the wordmark on the cut.  Held to 25.0."""
import math, functools, sys
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (PAPER, INK, BLACK, RED, RULE, BEAT, PlanePath, PlaneImage, Ribbon, fill, stroke, seg, ease_io,
                ease_expo_out, ease_expo_in, ease_expo_io, clamp01, render)
from wl import mono_on
import exp_d
from exp_d import scr_plane, line_pts, logo, ribbon_on, D0, P0, SHARDS, FOOT, T_SL, LOGO_X, LOGO_W, F
from tl import SEAM_67, LOCK as LOCK_REEL
from comp7 import PaperFloor, trim, spring
import shard7
import forge7
import outro7

LOCK = exp_d.LOCK                        # 3.663 in delta
END = 25.0 - SEAM_67 + BEAT              # 6.685
import cam8
HERO = cam8.play_window(488.0, 490.6)     # Phase 3C: (488.0, 491.75), the hero take up to its camera cut at 491.88


def delta(t):
    return t - SEAM_67 + BEAT


def hero_st(t):
    """C's final_st carried on at the same rate (0.7 x): 489.99 at the seam.
    Phase 3C: 2C froze it on 490.57 from reel 19.74 to 21.9.  Now it plays on inside its take and decelerates
    (0.70x at the seam -> 0.46x at 21.87, constant deceleration): slow motion into the release, never a held frame."""
    if not cam8.on():
        return min(490.57, 486.03 + 0.7 * (t - 13.255))
    x = t - SEAM_67
    if x <= 0:
        return 486.03 + 0.7 * (t - 13.255)
    s0 = 486.03 + 0.7 * (SEAM_67 - 13.255)
    xe = 21.87 - SEAM_67
    a = 2 * (s0 + 0.7 * xe - (HERO[1] - 0.05)) / xe ** 2
    x = min(x, xe)
    return s0 + 0.7 * x - 0.5 * a * x * x


# ------------------------------------------------------------------ timing (delta)
D_IN = BEAT                              # 0.611: the seam
T_GROW = (D_IN, D_IN + 0.15)             # the line completes the vertical (from the counter's height to the top)
T_PIV = (D_IN + 0.15, 1.5 * BEAT)        # pivots to the slant, landing on the half beat (0.916)
T_SWEEP = (0.93, 1.40)
T_ORB = (1.45, 3.35)
FLASH = {"C": 5.5, "A": 6.5, "B": 7.5, "D": 8.5}       # half beats: every one of them now inside the orbit
C_MID = 540 + 960 * T_SL
Y_C = 1144.0                             # screen height where C's line ends (the head at the next shot's plane)


def sweep_c(d):
    u = seg(d, *T_SWEEP, ease_io)
    return C_MID + (-300 - C_MID) * u, C_MID + (2400 - C_MID) * u


@functools.lru_cache(maxsize=1)
def copies():
    _, cs, _, _, _ = logo()
    uu = np.linspace(0, 1, 400)
    ee = [ease_io(x) for x in uu]
    out = []
    for k, (lo, hi) in cs.items():
        for c in (lo, hi):
            u = (C_MID - c) / (C_MID + 300) if c < C_MID else (c - C_MID) / (2400 - C_MID)
            out.append((k, c, T_SWEEP[0] + (T_SWEEP[1] - T_SWEEP[0]) * float(np.interp(u, ee, uu))))
    return out


_T = [0.0, T_ORB[0], 2.1, 2.75, T_ORB[1], END + 1]
if shard7.mode() == "B":                  # S7 Iteration 2 treatment B: the orbit weaves deeper between the panes
    _YAW = PchipInterpolator(_T, shard7.ORB_B["yaw"])
    _PIT = PchipInterpolator(_T, shard7.ORB_B["pit"])
    _DST = PchipInterpolator(_T, [D0, D0, 1150, 1500, D0, D0])
    _ROL = PchipInterpolator(_T, shard7.ORB_B["rol"])
else:
    _YAW = PchipInterpolator(_T, [0, 0, -40, 26, 0, 0])
    _PIT = PchipInterpolator(_T, [0, 0, 15, -10, 0, 0])
    _DST = PchipInterpolator(_T, [D0, D0, 1350, 1750, D0, D0])
    _ROL = PchipInterpolator(_T, [0, 0, -7, 5, 0, 0])


def camera(d):
    if forge7.mode() and d < forge7.CAM_END:          # It2B: the line-as-force prototypes carry their own camera
        return forge7.camera(d)
    # S7: after the lock the camera keeps travelling — a slow push towards the plate (the grid behind parallaxes)
    push = 1 - outro7.push_amount() * ease_io(clamp01((d - LOCK - 0.25) / (END - LOCK - 0.25)), 2)
    return wl.orbit(np.array([0.0, 0.0, D0]), float(_YAW(d)), float(_PIT(d)), float(_DST(d)) * push, F, float(_ROL(d)))


def plate_items(d, y0, lh):
    """S7: the end card is mounted as the last figure of the film — crop marks drawn on corner by corner,
    registration targets, a figure number (FIG. 1 on the page ... FIG. 11 here)."""
    items = []
    if d < LOCK + 1.2:
        return items
    x0, x1 = LOGO_X - 30.0, LOGO_X + LOGO_W + 30.0
    ya, yb = y0 - 90.0, y0 + lh + 70 + 92 + 80
    arm, gap = 34.0, 10.0
    for k, (cx_, cy_, sx, sy) in enumerate([(x0, ya, -1, -1), (x1, ya, 1, -1), (x1, yb, 1, 1), (x0, yb, -1, 1)]):
        u = seg(d, LOCK + 1.25 + 0.09 * k, LOCK + 1.6 + 0.09 * k, ease_expo_out)
        if u <= 0:
            continue
        p = skia.Path()
        p.moveTo(cx_ + sx * (gap + arm), cy_); p.lineTo(cx_ + sx * gap, cy_)
        p.moveTo(cx_, cy_ + sy * gap); p.lineTo(cx_, cy_ + sy * (gap + arm))
        items.append(PlanePath(P0, trim(p, 0, u), stroke(INK, 2.0, 0.9), order=-57, bounds=(cx_ - 80, cy_ - 80, 160, 160)))
    for k, (tx, ty) in enumerate([((x0 + x1) / 2, ya - 70), ((x0 + x1) / 2, yb + 70)]):
        r_ = 18.0 * spring(d, LOCK + 1.5 + 0.12 * k, 2.4, 0.45)
        if r_ > 0.5:
            p = skia.Path(); p.addCircle(tx, ty, r_)
            p.moveTo(tx - r_ * 1.7, ty); p.lineTo(tx + r_ * 1.7, ty); p.moveTo(tx, ty - r_ * 1.7); p.lineTo(tx, ty + r_ * 1.7)
            items.append(PlanePath(P0, p, stroke(INK, 1.6, 0.8), order=-57, bounds=(tx - 40, ty - 40, 80, 80)))
    items.append(mono_on(P0, "FIG. 11", x0, yb + 40, 22, INK, 0.75, chars=(d - LOCK - 1.7) * 30, order=-57))
    return [it for it in items if it is not None]


def _frame(t):
    d = delta(t)
    cam = camera(d)
    paths, cs, wrect, y0, lh = logo()
    items = []
    gp = scr_plane(9000.0)
    items.append(PaperFloor(gp, (-4000.0, -4000.0, 9000.0, 10000.0), tile_units=900.0 * 9000.0 / D0, fog=False, alpha=0.4))
    g = skia.Path()
    for k in range(-12, 26):
        x = 72 + 78 * k
        g.moveTo(x, -900); g.lineTo(x, 2800)
    for k in range(-10, 30):
        y = 96 * k
        g.moveTo(-900, y); g.lineTo(2000, y)
    items.append(PlanePath(gp, g, stroke(RULE, 1.6, 0.55 * seg(d, 1.1, 1.6)), bounds=(-900, -900, 2900, 3700), order=0))

    FORGE = forge7.mode() is not None and T_PIV[1] <= d < 3.56
    if FORGE:
        items += forge7.items(d, t, sys.modules[__name__], paths, cs)
    # 1. C's hero shot, wiped off by the two sweepers
    if d < T_SWEEP[1] + 0.05 and not (forge7.mode() and d >= T_PIV[1]):
        fp = scr_plane(8000.0)
        img = ol.grade_red(cam8.sharpen_hero(cam8.hero_frame(*HERO, hero_st(t))), mono_tone=(0.95, 0.94, 0.91), contrast=1.18)
        cl, cr = sweep_c(d) if d >= T_SWEEP[0] else (C_MID, C_MID)
        reg = skia.Path()
        if d < T_SWEEP[0]:
            reg.addRect(skia.Rect.MakeLTRB(-50, -50, 1130, 1970))
        else:
            for a, b in [(-3000, cl), (cr, 5000)]:
                reg.addPoly([skia.Point(a + 100 * T_SL, -100), skia.Point(b + 100 * T_SL, -100),
                             skia.Point(b - 2050 * T_SL, 2050), skia.Point(a - 2050 * T_SL, 2050)], True)
        items.append(PlaneImage(fp, img, wl.cover_rect(640, 268, 1080, 1920, 0.56, 0.5), clip=reg, order=0, fog=False))
    # 2. the line: completes the vertical -> pivots to the slant -> splits into two sweepers
    if d < T_SWEEP[1]:
        if d < T_PIV[1]:
            top = Y_C * (1 - seg(d, *T_GROW, ease_expo_out)) - 40 * seg(d, *T_GROW)
            a = 90.0 + (wl.SLANT - 90.0) * seg(d, *T_PIV, ease_expo_out)
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            if d < T_PIV[0]:
                vs = np.linspace(960 - 2100, 960 - top, 9)          # v measured upwards from the centre
            else:
                vs = np.linspace(-1500, 1500, 9)
            pts = P0.point(540 + vs * ca, 960 - vs * sa)
            flat = seg(d, D_IN, T_GROW[1], ease_io)
            if flat < 1:
                # C's line arrives in perspective (it runs away from the lens at the counter's height): a wedge,
                # 14 units wide at distance z -> 14 (y - 960) / 240 px.  It relaxes into the flat 12 px line.
                for wk, al, bl in ((14.0, 1.0, 0.0), (34.0, 0.25, 12.0)):
                    ys = np.linspace(top if d < T_PIV[0] else -540, 2100, 24)
                    wpx = (wk * np.clip(ys - 960, 0, None) / 240.0) * (1 - flat) + (12 if wk == 14 else 30) * flat
                    wpx = np.maximum(wpx, 12 * flat + 0.5)
                    poly = [skia.Point(540 - w_ / 2, y_) for w_, y_ in zip(wpx, ys)] + \
                           [skia.Point(540 + w_ / 2, y_) for w_, y_ in zip(wpx[::-1], ys[::-1])]
                    wp_ = skia.Path(); wp_.addPoly(poly, True)
                    pnt = fill(RED, al * (1 - flat) if bl else 1.0, blur=bl)
                    items.append(PlanePath(P0, wp_, pnt, order=-50 if not bl else -49))
            else:
                items.append(ribbon_on(P0, pts, 12, D0, order=-50))
        elif not FORGE:
            for c in sweep_c(d) if d >= T_SWEEP[0] else (C_MID,):
                items.append(ribbon_on(P0, line_pts(P0, c), 12, D0, order=-50))
    # 3. the copies, the shards
    conv = seg(d, 3.28, 3.56, ease_io)      # eased both ways: the expo-in landing smeared into ghosts
    for k, c, tb in ([] if forge7.mode() else copies()):
        if d < tb or d > 3.58:
            continue
        dd = SHARDS[k]
        pl = scr_plane(dd)
        cc = c + (exp_d.conv_c() - c) * conv
        grow = ease_expo_out((d - tb) / 0.12)
        items.append(ribbon_on(pl, line_pts(pl, cc), 12 * (0.4 + 0.6 * grow), dd, order=-30))
    for i, k in enumerate("ABCD" if not forge7.mode() or d >= 3.56 else ""):
        dd = SHARDS[k]
        pl = scr_plane(dd)
        outline_a = seg(d, 1.45, 1.75) * (1 - seg(d, 3.3, 3.5))
        if outline_a > 0:
            items.append(PlanePath(pl, paths[k], stroke(INK, 1.6 * dd / F, 0.8 * outline_a), order=-10))
        b_ = paths[k].computeTightBounds()
        r_ = wl.cover_rect(640, 268, b_.width(), b_.height())
        fimg = ol.grade_red(ol.frame(*FOOT[k][:2], FOOT[k][2] + d * 0.8)) if shard7.mode() == "B" and T_ORB[0] < d < 3.4 else None
        items += shard7.shard_items(k, paths[k], d, T_ORB, LOCK, fimg, (b_.left() + r_[0], b_.top() + r_[1], r_[2], r_[3]))
        tf = FLASH[k] * BEAT / 2
        fa = clamp01(1 - abs(d - tf - 0.06) / 0.16) if T_ORB[0] < d < T_ORB[1] else 0.0
        if fa > 0:
            b = paths[k].computeTightBounds()
            r = wl.cover_rect(640, 268, b.width(), b.height())
            fr = ol.grade_red(ol.frame(*FOOT[k][:2], FOOT[k][2] + d * 0.8))
            items.append(PlaneImage(pl, fr, (b.left() + r[0], b.top() + r[1], r[2], r[3]), clip=paths[k], alpha=fa,
                                    order=-12, fog=False))
        tfill = 2.95 + i * BEAT / 4
        u = seg(d, tfill, tfill + 0.26, ease_expo_out)
        if forge7.mode() in ("DRAW", "RAISE", "CUT6"):
            u = 1.0
        if u > 0:
            lo, hi = cs[k]
            cut = lo - 4 + (hi - lo + 8) * u
            half = skia.Path()
            half.addPoly([skia.Point(-3000 + 200 * T_SL, -200), skia.Point(cut + 200 * T_SL, -200),
                          skia.Point(cut - 2200 * T_SL, 2200), skia.Point(-3000 - 2200 * T_SL, 2200)], True)
            sp = skia.Op(paths[k], half, skia.PathOp.kIntersect_PathOp) or skia.Path()
            items.append(PlanePath(pl, sp, fill(BLACK), order=-11))
    # 4. one line: turns level under the wordmark, lifts it on the cut, settles as the hairline
    wx, wy, ww, wh = wrect
    base = wy + wh + 2
    if 3.56 <= d:
        rot = seg(d, 3.56, LOCK - 0.01, ease_expo_out)
        a = wl.SLANT * (1 - rot)
        px = (exp_d.conv_c() - base * T_SL) * (1 - rot) + (wx + ww / 2) * rot
        L = 1600 * (1 - rot) + (ww + 40) * rot
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        lift = seg(d, LOCK, LOCK + 0.20, ease_expo_out) * (1 - seg(d, LOCK + 0.28, LOCK + 0.55, ease_expo_io)) * (wh + 6)
        drop = seg(d, LOCK + 0.28, LOCK + 0.55, ease_io) * (y0 + lh + 70 - base)
        ylin = base - lift + drop
        widen = seg(d, LOCK + 0.55, LOCK + 1.25, ease_io)
        half_w = (L / 2) * (1 - widen) + 0.5 * (LOGO_W + 40) * widen
        cxl = px * (1 - widen) + (LOGO_X + LOGO_W / 2) * widen
        thick = 12 * (1 - widen) + 3 * widen
        vs = np.linspace(-half_w, half_w, 7)
        # S7: in the last second the hairline runs on, out of the right edge of frame: the line continues
        ext = (1400.0 - (cxl + half_w)) * ease_expo_in(clamp01((d - (END - 1.05)) / 0.85))
        if outro7.mode() != "2B":                     # It2C: the one-stroke slate decides the exit
            ext = outro7.exit_ext(d, cxl + half_w)
        vs = np.append(vs[:-1], [half_w, half_w + ext * 0.5, half_w + ext]) if ext > 1 else vs
        pts = P0.point(cxl + vs * ca, ylin - vs * sa)
        items.append(ribbon_on(P0, pts, thick, D0, order=-60))
        if d >= LOCK:
            rev = skia.Path()
            rev.addRect(skia.Rect.MakeLTRB(wx - 20, min(base - lift, wy + wh + 10), wx + ww + 20, wy + wh + 10))
            wp = paths["W"] if d > LOCK + 0.20 else (skia.Op(paths["W"], rev, skia.PathOp.kIntersect_PathOp) or skia.Path())
            items.append(PlanePath(P0, wp, fill(RED), order=-55))
    if outro7.mode() == "2B":
        items += plate_items(d, y0, lh)
    elif 3.56 <= d:
        items += outro7.items(d, y0, lh, 3.0)
    # 5. ONE LINE.
    if d > LOCK + 1.05:
        it, _ = wl.set_type(P0, "ONE LINE.", LOGO_X, y0 + lh + 70 + 92, 86, INK, 900, 62,
                            tracking=0.04 * (1 - ease_expo_out((d - LOCK - 1.05) / 0.8)), order=-56)
        items.append(it)
        items.append(mono_on(P0, "A SPECULATIVE FILM", LOGO_X + LOGO_W, y0 + lh + 70 + 40, 22, INK, 0.7,
                             anchor=(1, 0), chars=(d - LOCK - 1.25) * 40, order=-56))
        import v7
        if v7.on("credit", "ON"):     # author credit, typed on after the slate line
            items.append(mono_on(P0, "By @notsonihal", LOGO_X + LOGO_W, y0 + lh + 70 + 40 + 34, 22, INK, 0.7,
                                 anchor=(1, 0), chars=(d - LOCK - 1.55) * 40, order=-56))
    # the slant, measured while the lines are flat
    if T_SWEEP[0] < d < T_ORB[0] and forge7.mode() != "CUT6":
        a_ = seg(d, 0.95, 1.10)
        fade = 1 - seg(d, 1.30, T_ORB[0])
        arc = skia.Path(); r = 120.0
        arc.addArc(skia.Rect.MakeLTRB(540 - r, 960 - r, 540 + r, 960 + r), -wl.SLANT * a_, wl.SLANT * a_)
        arc.moveTo(540, 960); arc.lineTo(540 + 170, 960)
        items.append(PlanePath(P0, arc, stroke(INK, 2.0, fade), order=-40))
        items.append(mono_on(P0, "62.2°", 540 + 135, 960 - 70, 22, INK, fade, chars=(d - 0.97) * 40, order=-40))
    return render(cam, items, PAPER, fog=None)


def frame(t):
    import v7
    if v7.on("s7sep", "PUNCH"):        # X2: the punch-in is a hard cut: the frame that holds it is not blurred across it
        tc = SEAM_67 - BEAT + 0.916
        if abs(t - tc) < 0.25 / 30:
            t = tc + 0.25 / 30 + 1e-4
    d = delta(t)
    busy = T_ORB[0] < d < T_ORB[1] + 0.1 or T_GROW[0] < d < T_SWEEP[1] + 0.05 or 3.3 < d < LOCK + 0.6
    if 3.25 < d < 3.62:                      # the convergence: dense samples, shorter shutter
        return ol.mblur(_frame, t, n=11, shutter=0.35 / 30)
    return ol.mblur(_frame, t, n=7 if busy else 3, shutter=0.5 / 30)
