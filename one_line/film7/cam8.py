"""Phase 3 — camera choreography refinements (selected by v7 "p3": "1" default, "0" = Phase 2 / Iteration 2C motion).

Measured problems (stage7/iteration_03/phase3_camera/audit/camera_audit.md) and the fix for each:
  S2 THE FOLD   the lateral truck went out and back (x 465 -> 1557 -> 302) and the look target slid sideways while the
                camera still looked straight down (an ~18 deg image spin in two frames at 4.88).  Now: pos and target
                leave the page together (no spin); one right-to-left truck from 5.3 that keeps decelerating through
                the hang into the dive (was: finished at 6.4, then a dead hold).
  S3 THE CHASE  bank = clip(second difference of the line's x) -> roll steps of 5 deg in 1/120 s, jitter 7.9-8.5.
                Now: the bank follows a Gaussian-smoothed lateral acceleration with a soft (tanh) limit.
  S4 CORRIDOR   bank swung to +-25 deg at 130 deg/s.  Now: smoothed heading change, gain 0.42, soft limit 11 deg.
  S5 THE WHIP   the move out of TIME RELIEF had two speed humps (Pchip zero-slope at a key + the catch-up ramp): a
                zigzag.  Now: the same path, re-timed by arc length on the reel clock with one acceleration and one
                deceleration."""
import math
import numpy as np
import v7


def on():
    return v7.on("p3", "1")


def soft(x, lim):
    return lim * math.tanh(x / lim)


def gsmooth(fn, t, sigma, n=4):
    ks = np.arange(-n, n + 1)
    w = np.exp(-0.5 * (ks / (n / 2.0)) ** 2); w /= w.sum()
    h = sigma * 2.0 / n
    return float(sum(wi * fn(t + k * h) for wi, k in zip(w, ks)))


def unwarp(tp):
    """Reel time for a path time (inverse of cine7.warp; monotonic)."""
    import cine7
    lo, hi = tp - 1.0, tp + 1.0
    for _ in range(40):
        m = 0.5 * (lo + hi)
        if cine7.warp(m) < tp:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


class ArcRetime:
    """Keep a camera path's shape, replace its timing: arc length along pos(tau) follows a cubic Hermite in reel time
    with zero start velocity and the path's own end velocity (so it joins what follows without a kink)."""

    def __init__(self, P, ta, tb, ra, rb, n=600, v0=0.0):
        self.ta, self.tb, self.ra, self.rb = ta, tb, ra, rb
        tau = np.linspace(ta, tb, n)
        pts = P(tau)
        cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
        self.tau, self.cum, self.L = tau, cum, cum[-1]
        v_end = np.linalg.norm(P(tb) - P(tb - 1e-3)) / 1e-3          # path speed per path-second at tb
        self.m = v_end * (rb - ra) / self.L                            # end slope of the normalised profile
        self.m0 = v0 * (rb - ra) / self.L                              # start slope (path speed per reel second)

    def __call__(self, reel_t):
        u = min(max((reel_t - self.ra) / (self.rb - self.ra), 0.0), 1.0)
        h = (-2 * u ** 3 + 3 * u ** 2) + self.m * (u ** 3 - u ** 2) + self.m0 * (u ** 3 - 2 * u ** 2 + u)
        return float(np.interp(h * self.L, self.cum, self.tau))


# ------------------------------------------------------------------ 3C: footage that plays on instead of freezing
_PW = {}


def play_window(a, z):
    """The shot's Phase 3 playing window: the last window `media.py retime` gave it (inside its own continuous take,
    verified free of camera cuts), else (a, z).  Without the registry (or with p3 off) always (a, z)."""
    if not on():
        return a, z
    k = (round(a, 3), round(z, 3))
    if k not in _PW:
        import os, sys
        w = (a, z)
        if os.environ.get("OL_MEDIA_REGISTRY", "off") not in ("", "off"):
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
            import media
            reg = media.load()
            sid = reg["window_index"].get(f"{k[0]}-{k[1]}")
            if sid and reg["shots"][sid].get("windows"):
                w = tuple(reg["shots"][sid]["windows"][-1])
        _PW[k] = w
    return _PW[k]


def footage(a, z, st0, rate, el, el_end):
    """(a, z_play, st) for a usage that starts at source time st0, plays at `rate`, and is on screen for el_end s.
    Phase 2: st = min(z, st0 + rate*el) -> it froze on z.  Phase 3: the window is the take; if the take is long
    enough the rate is unchanged, otherwise the playback decelerates (constant deceleration, ending no slower than
    1/4 of the rate) or, if even that cannot fit, runs uniformly slower, so the source reaches the take's end
    exactly when the usage leaves the screen: slow motion, never a held frame."""
    el = max(0.0, el)
    if not on():
        return a, z, min(z, st0 + rate * el)
    a2, z2 = play_window(a, z)
    need = st0 + rate * el_end
    if el_end <= 0 or need <= z2:
        st = st0 + rate * el
    else:
        k = 2 * (need - z2) / el_end ** 2
        if k * el_end <= 0.75 * rate:
            e = min(el, el_end)
            st = st0 + rate * e - 0.5 * k * e * e
        else:
            st = st0 + (z2 - st0) / el_end * el
    return a2, z2, min(st, z2 - 1e-3)


# ------------------------------------------------------------------ 3D: detail in magnified footage
_SH = {}
SHARPEN = [0.0]          # set by the S7 / S6 full-frame call sites (amount); 0 = off


def sharpen(img, amount=0.7, sigma=1.4):
    """Unsharp mask at source resolution for footage drawn at > 2x its source pixels (the S6/S7 full-frame hero).
    Memoised by the identity of the (read-only, cached) source frame, so the grade memo downstream still hits."""
    if not on() or amount <= 0:
        return img
    import cv2
    k = (id(img), amount, sigma)
    e = _SH.get(k)
    if e is not None and e[0] is img:
        return e[1]
    f = img.astype(np.float32)
    out = np.clip(f + amount * (f - cv2.GaussianBlur(f, (0, 0), sigma)), 0, 255).astype(np.uint8)
    out.flags.writeable = False
    _SH[k] = (img, out)
    if len(_SH) > 64:
        _SH.pop(next(iter(_SH)))
    return out


def sharpen_hero(img):
    """The full-frame hero (S6 counter -> S7): v7 "sharp" = amount x 10 ("0" off)."""
    return sharpen(img, float(v7.V.get("sharp", "6")) / 10.0)


def hero_frame(a, z, st):
    """The full-frame hero (S6 counter -> S7 CUT) plays in slow motion (0.46-0.70x).  24 fps footage at that rate on a
    30 fps timeline steps (a new source frame every 2-3 output frames: judder, measured in the optical flow).  Phase 3
    reads it from the motion-interpolated 96 fps decode of the same window (v7 "smooth" = "1"; "0" = stepped)."""
    import ol
    return ol.frame(a, z, st, smooth=on() and v7.V.get("smooth", "1") == "1")
