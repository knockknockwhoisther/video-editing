"""Stage 7 / Iteration 2 — the crest (S4 -> S5): the exit window comes apart in time as the camera goes over it.

The window is cut into horizontal slats. Each slat shows the rider a little earlier than the one above it (a slit-scan:
time becomes visible as a shear through the image) and is labelled with its offset.
  A  LOUVRES: the slats hinge open top-first on springs (the film's hinge grammar), turn their faces up to the
     rising camera and catch the top light; the type world shows through the gaps; the line threads them.
  B  TIME RELIEF: the slats step back in depth, each later one further away — a staircase of moments the camera
     descends over into the type world.
  B2 TIME RELIEF, round 2: seven deeper slats (a staircase that reads as architecture, not a flicker), larger
     offset labels, and the steps dissolve into the black as the camera passes over them (no footage left behind).
  C  LOUVRES + ECHOES: A, with each slat leaving two decaying echoes of its earlier angles (frame echoes).
  0  Iteration 1 (the window as one plane)."""
import math
import numpy as np, skia
import ol, wl
from ol import PlanePath, PlaneImage, Plane, fill, stroke, path_poly, seg, ease_io, clamp01
from wl import mono_on
import corridor as co
from comp7 import spring
import v7
import light7
from tl import SEAM_45, PORTAL

N = 10
T0 = SEAM_45 - 0.40          # starts while the window fills the frame, carries across the seam
LIGHT = np.array([-0.35, -1.0, 0.15]); LIGHT /= np.linalg.norm(LIGHT)     # toward the light: above, camera side


def mode():
    return v7.V.get("crest", "0")


# ------------------------------------------------------------------ It2C: the line and the steps, geometrically bound
# relief  ARC    It2B: the line arcs over the staircase.
#         STAIR  the line walks down the stairs: over the top step, then down the staircase's profile just beside the
#                slats -- seven risers, six treads, a right-angle turn at every depth transition -- onto the floor.
#         FRAME  on the steps the line is divided across the time layers (each slat shows it displaced), and it
#                reconnects into one straight line at the instant the camera's glide passes the alignment point;
#                then it frames the staircase: over the top, along the roofline, one plumb drop to the floor.
TREAD = 176.0                     # 6 treads: the last riser lands in the gap between the flat T and H
TSTAR = 12.86                     # path time of the alignment (the glide's apex: the camera is momentarily still)


def relief():
    return v7.V.get("relief", "ARC") if mode() == "B2" else "ARC"


def push(i, t):
    if relief() == "ARC":
        u = spring(t, T0 + 0.18 + 0.045 * i, 1.05 + 0.04 * i, 0.55)
        return 340.0 * i * clamp01(u) ** 1.2
    return TREAD * i * spring(t, T0 + 0.10 + 0.03 * i, 2.4, 0.8)      # firmer: the stairs settle, then are walked


def gone_k(t):
    if relief() == "ARC":
        return 1.0 - seg(t, SEAM_45 + 0.10, SEAM_45 + 0.30, ease_io)
    return 1.0 - seg(t, 13.02, 13.32, ease_io)


_CAMW = {}


def cam_in_window():
    """The typeworld camera at TSTAR, in window coordinates (x, y, depth along the window normal)."""
    if "c" not in _CAMW:
        import typeworld as tw
        c = tw.camera(TSTAR).pos
        W = tw.WINDOW
        d = np.asarray(c, float) - np.asarray(W.O, float)
        _CAMW["c"] = (float(d @ np.asarray(W.ex, float)), float(d @ np.asarray(W.ey, float)), float(d @ W.normal))
    return _CAMW["c"]


def aligned_segment(i, hs):
    """FRAME: where slat i must carry its piece of the line so that, from the camera at TSTAR, all the pieces
    project onto the one window line x = w/2 and abut end to end (x along the window, y range on the slat)."""
    cx, cy, cd = cam_in_window()
    w = co.EXIT_W
    ps = [push(j, TSTAR) for j in range(7)]

    def proj_y(y, p):                    # slat point (y at depth p) -> window plane y, seen from the camera
        return cy + (y - cy) * (-cd) / (p - cd)

    def unproj_y(y0, p):
        return cy + (y0 - cy) * (p - cd) / (-cd)
    p = ps[i]
    x = cx + (w / 2 - cx) * (p - cd) / (-cd)
    top = 0.0 if i == 0 else unproj_y(proj_y(i * hs, ps[i - 1]), p)
    return x, top, (i + 1) * hs


def line_on_steps(t):
    """It2B: while the B2 crest is up, the climb segment of the line is drawn on the steps instead."""
    return mode() == "B2" and t >= T0


def _cf(k):
    m = [k, 0, 0, 0, 0, 0, k, 0, 0, 0, 0, 0, k, 0, 0, 0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix([float(v) for v in m])


def slat_plane(W, yc, th, push):
    """Slat about the window's horizontal line y = yc, turned by th (top edge away from the camera), pushed back."""
    n = W.normal
    a = math.radians(th)
    ey = np.asarray(W.ey, float) * math.cos(a) - n * math.sin(a)
    c = W.point(0.0, yc) + n * push
    return Plane(c - ey * yc, W.ex, ey)


def lag(i, t):
    return 0.075 * i * seg(t, T0, T0 + 0.55, ease_io)


def crest_items(W, t, cam=None):
    m = mode()
    if cam is None:
        cam = co.camera(t)
    n_ = 7 if m == "B2" else N
    w, h = co.EXIT_W, co.EXIT_H
    hs = h / n_
    gone = gone_k(t) if m == "B2" else 1.0
    if gone <= 0.0:
        return []
    stc = max(0.0, t - PORTAL)
    f0 = -W.normal                       # the window's face looks back down the corridor
    d0 = float(np.dot(f0, LIGHT))
    items = []
    for i in range(n_):
        yc = (i + 0.5) * hs
        u = spring(t, T0 + 0.18 + 0.045 * i, 1.05 + 0.04 * i, 0.55)
        th, push = 0.0, 0.0
        if m in ("A", "C"):
            th = 74.0 * u
        if m == "B":
            push = 210.0 * (i + 1) * clamp01(u) ** 1.2
        if m == "B2":            # It2B: the top step stays in the window plane (the line runs on over it); lower = earlier = deeper
            push = globals()["push"](i, t)
        L = lag(i, t)
        poses = [(th, push, gone, L)]
        if m == "C":
            for k, al in ((1, 0.32), (2, 0.14)):
                u2 = spring(t - 0.05 * k, T0 + 0.18 + 0.045 * i, 1.05 + 0.04 * i, 0.55)
                poses.append((74.0 * u2, 0.0, al, lag(i, t - 0.05 * k) + 0.04 * k))
        for th_, push_, al, L_ in reversed(poses):
            pl = slat_plane(W, yc, th_, push_)
            clip = path_poly(ol.rect_poly(0, i * hs, w, hs + 0.6))
            f = -pl.normal
            facing = float(np.dot(cam.pos - pl.point(w / 2, yc), f)) > 0
            if not facing:
                items.append(PlanePath(pl, clip, fill(co.PAPER_ON_BLACK * 0.82, al), order=1.0))
                continue
            k = float(np.clip(1.0 + 0.55 * (float(np.dot(f, LIGHT)) - d0), 0.55, 1.35))
            left = co.grade_black(ol.frame(co.EXIT_L[0], co.EXIT_L[1], max(co.EXIT_L[0], co.EXIT_L[2] + stc * 0.9 - L_)))
            right = co.grade_black(ol.frame(co.EXIT_R[0], co.EXIT_R[1], max(co.EXIT_R[0], co.EXIT_R[2] + stc * 0.2 - L_)))
            items.append(PlaneImage(pl, left, wl.cover_rect(640, 268, w, h, 0.52, 0.5), clip=clip, order=2, alpha=al,
                                    color_filter=_cf(k)))
            rc = skia.Op(clip, path_poly(ol.rect_poly(w / 2, 0, w / 2, h)), skia.PathOp.kIntersect_PathOp)
            items.append(PlaneImage(pl, right, wl.cover_rect(640, 268, w, h, 0.56, 0.5, zoom=1.08), clip=rc, order=1,
                                    alpha=al, color_filter=_cf(k)))
            if m == "B2" and al == gone:         # It2B: the line rides the steps, each step showing it at its own moment
                ch = seg(t - L_, co.T_CLIMB[0], co.T_CLIMB[1], ease_io) * (h - 40)
                ya, yb = max(i * hs, h - ch), min((i + 1) * hs, h - 3)
                lx = w / 2
                if relief() == "FRAME":          # each time layer carries its piece where the alignment needs it
                    k_ = seg(t, T0 + 0.05, T0 + 0.35, ease_io)
                    ax, atop, abot = aligned_segment(i, hs)
                    lx = w / 2 + (ax - w / 2) * k_
                    ya = max(i * hs + (atop - i * hs) * k_, h - ch)
                    yb = min(abot, h - 3)
                if yb > ya + 1:
                    ln = skia.Path(); ln.moveTo(lx, ya); ln.lineTo(lx, yb)
                    items.append(PlanePath(pl, ln, stroke(ol.RED, 34.0, 0.25 * al), order=-0.6))
                    items.append(PlanePath(pl, ln, stroke(ol.RED, 12.0, al), order=-0.7))
                    items.append(PlanePath(pl, ln, stroke(light7.HOT, 3.6, 0.9 * al), order=-0.8))
            if al == gone:
                tilt = abs(math.sin(math.radians(th_)))
                if tilt > 0.05 or push_ > 1:
                    e = skia.Path(); e.moveTo(0, i * hs); e.lineTo(w, i * hs)
                    items.append(PlanePath(pl, e, stroke(co.PAPER_ON_BLACK, 3.0, 0.35 + 0.6 * max(tilt, min(1, push_ / 400))),
                                           order=0.5))
                if L_ > 0.005:
                    big = m == "B2"
                    it = mono_on(pl, f"-{L_:.2f} S", 30 if big else 24, i * hs + (26 if big else 18), 34 if big else 22,
                                 co.PAPER_ON_BLACK, 0.85 * al,
                                 chars=(t - T0 - 0.05 * i) * 40, order=0.4)
                    if it is not None:
                        items.append(it)
    items.append(mono_on(W, f"SRC {ol.tc(co.EXIT_L[2] + stc * 0.9)}", 40, h - 70, 22, co.PAPER_ON_BLACK, 0.9 * (1 - seg(t, T0, T0 + 0.2)),
                         order=-2.0))
    return [it for it in items if it is not None]
