"""Stage 7 / Iteration 2B: camera choreography that applies to the whole film.

TIME RELIEF speed ramp. Over the crest the film's own clock slows: at the deepest point it runs at 0.28× while the
camera glides sideways past the time staircase, so the steps separate in parallax. It then runs at about 2×
into the type world and rejoins real time at 13.70 s. Picture only: the mix is not re-timed.
`warp(t)` maps reel time to path time; every world is rendered at path time. `rate(t)` scales the motion-blur
shutter, so slow motion is crisp and the catch-up is smeared.
Selected by v7 "cam": "2B" (default) or "0" (Iteration 2 timing)."""
import math
import numpy as np
import ol
import v7

R0, R1 = 12.30, 13.70
SLOW = (13.00, 0.42, -0.72)        # centre, half width, amplitude of the slowdown (rate 1 - 0.72 = 0.28)
FAST_HW = 0.28
FAST_C = R1 - FAST_HW


def on():
    return v7.on("cam", "2B")


def _bump(t, c, hw):
    return 0.5 * (1 + math.cos(math.pi * (t - c) / hw)) if abs(t - c) < hw else 0.0


def _bump_int(t, c, hw):
    """Integral of _bump from -inf to t."""
    if t <= c - hw:
        return 0.0
    if t >= c + hw:
        return hw
    u = t - (c - hw)
    return 0.5 * u - 0.5 * hw / math.pi * math.sin(math.pi * u / hw)


_FAST_A = -SLOW[2] * SLOW[1] / FAST_HW      # the catch-up repays exactly the time the slowdown took


def rate(t):
    if not on() or not (R0 < t < R1):
        return 1.0
    return 1.0 + SLOW[2] * _bump(t, SLOW[0], SLOW[1]) + _FAST_A * _bump(t, FAST_C, FAST_HW)


def warp(t):
    if not on() or not (R0 < t < R1):
        return t
    return t + SLOW[2] * _bump_int(t, SLOW[0], SLOW[1]) + _FAST_A * _bump_int(t, FAST_C, FAST_HW)


def crest_glide(tp):
    """Sideways glide past the staircase (world units along the window's horizontal axis), in path time."""
    if not on():
        return 0.0
    return 520.0 * _bump(tp, 12.86, 0.40)


SHUTTER_K = [1.0]
_orig_mblur = ol.mblur


def _mblur(fn, t, n=1, shutter=0.5 / 30):
    k = SHUTTER_K[0]
    return _orig_mblur(fn, t, n=n, shutter=shutter * k)


ol.mblur = _mblur
