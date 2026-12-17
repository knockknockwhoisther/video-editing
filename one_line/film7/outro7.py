"""Stage 7 / Iteration 2C: the final three seconds, ONE STROKE outro slate.

The slate is drawn by the surviving red line in one continuous stroke: the line that cut the mark is the pen that
finishes the film.  Both versions share the same lock (the line lifts the wordmark, drops, and widens into the
hairline under the mark) and the same last gesture: the line leaves the frame to the right at the hairline's height.
The line continues.

  R  RESTRAINED  The hairline is the only stroke.  "ONE LINE." settles under it, a long held stillness, a 3 % push,
                 then the head runs on out of frame.  No plate furniture.
  A  ANIMATED    From the hairline's right end the pen keeps going: down, along the foot, up the left side, across
                 the top, down again to the junction.  It draws the plate (a figure with a caption panel, the hairline
                 as its rule) in one stroke, and stamps registration targets as it passes.  "FIG. 11" types in the
                 caption.  It holds at the junction, then exits right.  6 % push.
  2B             Iteration 2B's S8 (crop marks, registration targets, FIG. 11, hairline run-off).
Selected with S7V="outro=R|A|2B"."""
import math
import numpy as np, skia
import ol, wl
from ol import INK, RED, PlanePath, stroke, seg, ease_io, ease_expo_out, ease_expo_in, clamp01
from wl import mono_on
from exp_d import P0, D0, LOGO_X, LOGO_W, ribbon_on
from comp7 import spring
import v7

LOCK = 3.663
END = 6.685


def mode():
    return v7.V.get("outro", "R")


def push_amount():
    return {"R": 0.03, "A": 0.06}.get(mode(), 0.05)


def exit_ext(d, xr):
    """How far past its right end the hairline has run (the exit), in design units."""
    if mode() == "A":
        return 0.0                                     # A's exit is the end of the plate stroke
    return (1400.0 - xr) * ease_expo_in(clamp01((d - (END - 1.05)) / 0.85))


def _plate(y0, lh):
    ylin = y0 + lh + 70
    x0, x1 = LOGO_X - 20.0, LOGO_X + LOGO_W + 20.0
    ya, yb = y0 - 90.0, ylin + 92 + 62 + 78
    return x0, x1, ya, yb, ylin


T_PEN = (LOCK + 1.22, LOCK + 2.30)          # the plate stroke
T_EXIT = (END - 1.00, END - 0.22)           # the exit (A)


def _pen_path(y0, lh):
    x0, x1, ya, yb, ylin = _plate(y0, lh)
    return np.array([(x1, ylin), (x1, yb), (x0, yb), (x0, ya), (x1, ya), (x1, ylin), (1400.0, ylin)], float)


def _cum(P):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    return L


def _partial(P, L, s):
    out = [P[0]]
    for i in range(1, len(P)):
        if L[i] <= s:
            out.append(P[i])
        else:
            a = (s - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
            out.append(P[i - 1] + (P[i] - P[i - 1]) * a)
            break
    return np.array(out)


def _dense(P, step=30.0):
    out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        m = max(1, int(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k for k in np.linspace(0, 1, m + 1)[1:]]
    return np.array(out)


def _target(tx, ty, r_, a=0.8):
    p = skia.Path(); p.addCircle(tx, ty, r_)
    p.moveTo(tx - r_ * 1.7, ty); p.lineTo(tx + r_ * 1.7, ty); p.moveTo(tx, ty - r_ * 1.7); p.lineTo(tx, ty + r_ * 1.7)
    return PlanePath(P0, p, stroke(INK, 1.6, a), order=-57, bounds=(tx - 40, ty - 40, 80, 80))


def items(d, y0, lh, thick):
    m = mode()
    out = []
    if m != "A" or d < T_PEN[0]:
        return out
    P = _pen_path(y0, lh)
    L = _cum(P)
    frame_len = L[5]
    s = frame_len * ease_io(clamp01((d - T_PEN[0]) / (T_PEN[1] - T_PEN[0])), 2)
    if d >= T_EXIT[0]:
        s = frame_len + (L[6] - frame_len) * ease_expo_in(clamp01((d - T_EXIT[0]) / (T_EXIT[1] - T_EXIT[0])))
    part = _partial(P, L, s)
    if len(part) >= 2:
        pts = P0.point(*_dense(part).T)
        out.append(ribbon_on(P0, pts, thick, D0, order=-60.5))
    # printing details, stamped by the pen as it passes
    x0, x1, ya, yb, ylin = _plate(y0, lh)
    xm = (x0 + x1) / 2
    passes = [(L[1] + (x1 - xm), (xm, yb + 64)), (L[3] + (xm - x0), (xm, ya - 64))]
    for k, (sp, (tx, ty)) in enumerate(passes):
        if s >= sp:
            tp = T_PEN[0] + (T_PEN[1] - T_PEN[0]) * (sp / frame_len)       # approx: when the pen was there
            r_ = 16.0 * spring(d, tp, 2.6, 0.5)
            if r_ > 0.5:
                out.append(_target(tx, ty, r_))
    if s >= L[2]:
        out.append(mono_on(P0, "FIG. 11", x0 + 24, yb - 44, 22, INK, 0.75, chars=(d - T_PEN[0] - 0.55) * 30, order=-57))
    return [it for it in out if it is not None]
