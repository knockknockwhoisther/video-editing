"""S4 THE CORRIDOR — the black world behind the visor (world coordinates, continuing from the paper world).
A corridor whose walls are footage, an S-bend, and the portrait exit window that the line climbs and splits."""
import math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (PAPER, BLACK, RED, PlanePath, PlaneImage, Plane, line_items, fill, stroke, path_poly, seg, ease_io,
                clamp01, render, Cam)
from wl import mono_on
from tl import PORTAL, SEAM_45
from portal import ZP, VX, HV, CAM_DX, CAM_DY

BLACK_FOG = (BLACK, 3400.0, 700.0)
PAPER_ON_BLACK = np.array([0.93, 0.925, 0.9])
S_END = 8400.0
EXIT_W, EXIT_H = 1080.0, 1920.0
WALL_CLIPS = [(488.0, 490.6, 488.4), (630.0, 636.0, 632.4), (244.0, 248.6, 245.2), (43.6, 48.4, 45.6),
              (666.0, 674.0, 669.6), (753.4, 754.6, 753.5), (617.6, 622.0, 619.3), (649.6, 650.6, 649.7),
              (449.4, 450.0, 449.4), (127.6, 131.2, 129.0)]
WALL_W = 1180.0
WALL_H = WALL_W * 268 / 640
WALL_OFF, WALL_BASE = 640.0, -40.0
EXIT_L = (112.0, 116.8, 112.6)       # the exit window: one rider, then two moments of him
EXIT_R = (112.0, 116.8, 116.0)
T_CLIMB = (PORTAL + 2.15, PORTAL + 2.75)


def heading(s):
    return -50 * seg(s, 900, 3000) + 100 * seg(s, 3000, 6000) - 50 * seg(s, 6000, 7400)


@functools.lru_cache(maxsize=1)
def corridor():
    ss = np.arange(0, S_END + 1e-6, 10.0)
    ps = np.radians([heading(s) for s in ss])
    x = VX + np.concatenate([[0], np.cumsum(np.sin(ps[:-1]) * 10)])
    z = ZP + np.concatenate([[0], np.cumsum(np.cos(ps[:-1]) * 10)])
    return ss, x, z


def C(s, y=0.0):
    ss, x, z = corridor()
    return np.array([np.interp(s, ss, x), y, np.interp(s, ss, z)])


def right_of(s):
    a = math.radians(heading(s))
    return np.array([math.cos(a), 0.0, -math.sin(a)])


END_C = C(S_END)
EXIT = Plane(END_C + np.array([-EXIT_W / 2, -EXIT_H, 0.0]), (1, 0, 0), (0, 1, 0))


def corridor_pts():
    """The line from the visor onwards: down to the corridor floor, along it, up the exit window."""
    pts = []
    for s in np.arange(60, S_END - 40, 30.0):
        y = -HV + (HV - 3) * ease_io(seg(s, 300, 2300, lambda u: u))
        pts.append(C(s, y))
    for h in np.linspace(3, EXIT_H - 40, 60):
        pts.append(END_C + np.array([0.0, -h, -2.0]))
    return pts


_SK = PchipInterpolator([PORTAL, PORTAL + 0.5, PORTAL + 1.3, PORTAL + 2.0, PORTAL + 2.55, SEAM_45, SEAM_45 + 0.4],
                        [0.0, 2100.0, 4600.0, 6500.0, 7250.0, 7400.0, 7400.0])


def cam_s(t):
    return float(_SK(min(t, SEAM_45 + 0.4)))


def camera(t):
    s = cam_s(t)
    w2 = seg(t, PORTAL + 1.7, PORTAL + 2.9)
    side = CAM_DX * (1 - w2)
    y = -HV - CAM_DY + (HV + CAM_DY - 300) * seg(t, PORTAL, PORTAL + 0.9) + (300 - EXIT_H / 2) * seg(t, PORTAL + 1.75, PORTAL + 2.95)
    pos = C(s, y) + right_of(s) * side
    look = C(min(s + 1200, S_END), -190.0) + right_of(s) * side * 0.4
    through = np.array([VX + CAM_DX, -HV - CAM_DY, ZP + 1700.0])
    look = through + (look - through) * seg(t, PORTAL, PORTAL + 0.55)
    centre = EXIT.point(EXIT_W / 2, EXIT_H / 2)
    look = look * (1 - w2) + centre * w2
    roll = 0.6 * (heading(s + 900) - heading(s + 100)) * (1 - w2)
    import cam8
    if cam8.on():                                     # Phase 3: smoothed heading change, gentler gain, soft limit
        rr = np.mean([heading(s + d + 900) - heading(s + d + 100) for d in (-240.0, -120.0, 0.0, 120.0, 240.0)])
        roll = cam8.soft(0.42 * rr, 11.0) * (1 - w2)
    f = 420 + 480 * seg(t, PORTAL, PORTAL + 0.6) + 100 * seg(t, PORTAL + 1.7, PORTAL + 2.95)
    import cine7                                      # It2B: glide sideways past the time staircase (pivot on its centre)
    pos = pos + np.asarray(EXIT.ex, float) * cine7.crest_glide(t)
    return Cam.look(pos, look, roll, f)


@functools.lru_cache(maxsize=1)
def walls():
    out, k = [], 0
    for sa in np.arange(500.0, S_END - 1300.0, WALL_W + 60):
        sb = sa + WALL_W
        for side in (-1, 1):
            A = C(sa) + right_of(sa) * WALL_OFF * side
            B = C(sb) + right_of(sb) * WALL_OFF * side
            o, d = (A, B - A) if side < 0 else (B, A - B)
            w = float(np.linalg.norm(d))
            pl = Plane(o + np.array([0, WALL_BASE - WALL_H, 0]), d / w, (0, 1, 0))
            out.append((pl, w, WALL_CLIPS[k % len(WALL_CLIPS)], (sa + sb) / 2, side))
            k += 1
    return out


def grade_black(img):
    return ol.grade_red(img, mono_tone=(0.93, 0.92, 0.89), contrast=1.2, lift=-0.04)


def exit_items(plane, t, w=EXIT_W, h=EXIT_H, split=None):
    """The exit window's footage (and, once split, the second moment on its right half)."""
    stc = max(0.0, t - PORTAL)
    items = []
    left = grade_black(ol.frame(EXIT_L[0], EXIT_L[1], EXIT_L[2] + stc * 0.9))
    items.append(PlaneImage(plane, left, wl.cover_rect(640, 268, w, h, 0.52, 0.5),
                            clip=path_poly(ol.rect_poly(0, 0, w, h)), order=2))
    if split:
        right = grade_black(ol.frame(EXIT_R[0], EXIT_R[1], EXIT_R[2] + stc * 0.2))
        items.append(PlaneImage(plane, right, wl.cover_rect(640, 268, w, h, 0.56, 0.5, zoom=1.08),
                                clip=path_poly(ol.rect_poly(w / 2, 0, w / 2, h)), order=1))
        items.append(mono_on(plane, f"SRC {ol.tc(EXIT_L[2] + stc * 0.9)}", 40, h - 70, 22, PAPER_ON_BLACK, 0.9, order=-2.0))
        items.append(mono_on(plane, f"SRC {ol.tc(EXIT_R[2] + stc * 0.2)}", w - 40, h - 70, 22, PAPER_ON_BLACK, 0.9,
                             anchor=(1, 0), order=-2.0))
    return items


def black_items(t, lp, s_head, s_from, s_floor_end):
    items = wl.grid_items(alpha=1.0, width=1.6, col=np.array([0.16, 0.16, 0.155]), x0=-6000, x1=7000,
                          y0=-float(END_C[2]), y1=-ZP)
    for g in items:          # the floor is always underneath: sort it from far behind the exit window
        g.anchor = (float(END_C[0]), -float(END_C[2]) - 4000.0)
    stc = max(0.0, t - PORTAL)
    for pl, w, (a_, z_, st_), sc, side in walls():
        import cam8
        fa, fz, fst = cam8.footage(a_, z_, st_, 0.85, stc, SEAM_45 + 0.05 - PORTAL)        # Phase 3C: no freeze
        img = grade_black(ol.frame(fa, fz, fst))
        wi = PlaneImage(pl, img, wl.cover_rect(640, 268, w, WALL_H), clip=path_poly(ol.rect_poly(0, 0, w, WALL_H)), order=0)
        wi._wall = True                                      # S7: the light pass finds the walls by this tag
        items.append(wi)
        items.append(mono_on(pl, f"SRC {ol.tc(fst)}", 0, WALL_H + 26, 20, PAPER_ON_BLACK, 0.75, order=-1))
        tk = skia.Path(); tk.moveTo(0, -30); tk.lineTo(0, WALL_H + 60)
        items.append(PlanePath(pl, tk, stroke(PAPER_ON_BLACK, 2.0, 0.5), order=-1))
    climb = clamp01((s_head - s_floor_end) / (EXIT_H - 40))
    import crest7
    if crest7.mode() in ("A", "B", "B2", "C") and t >= crest7.T0:
        ex_ = crest7.crest_items(EXIT, t)
    else:
        ex_ = exit_items(EXIT, t, split=climb > 0.98)
    for it in ex_:
        if isinstance(it, PlaneImage):
            it._wall = True
            it._exit = True
    items += ex_
    sf = min(s_head, s_floor_end)
    items += line_items(lp, s_from, sf, 26.0, RED, normals=(0, -1, 0), chunk=260.0, order=-3, alpha=0.3, blur=10)
    items += line_items(lp, s_from, sf, 12.0, RED, normals=(0, -1, 0), chunk=260.0, order=-4)
    if s_head > s_floor_end and not crest7.line_on_steps(t):
        items += line_items(lp, s_floor_end - 2, s_head, 12.0, RED, normals=(0, 0, 1), chunk=200.0, order=-4)
    return items


def head_after_portal(t, s_V, s_floor_end):
    base = s_V + cam_s(t) + 1500 + 1500 * seg(t, PORTAL + 1.4, T_CLIMB[0])
    return min(base, s_floor_end) + seg(t, *T_CLIMB, ease_io) * (EXIT_H - 40)
