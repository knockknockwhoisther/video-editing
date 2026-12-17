"""The portal photograph (head-on rider, 12:00.9) standing across the paper world, and its visor hole."""
import functools
import numpy as np, skia
import cx, ol, wl
from ol import seg, ease_expo_out
import exp_a, exp_b
from tl import SEAM_23, PORTAL

ZP = 12000.0                         # the photograph stands across the page at world z = ZP
WP, HP, PB = exp_b.WP, exp_b.HP, exp_b.PB
K_P = exp_b.K_P
CLIP_P = exp_b.CLIP_P
P_LOCAL = PORTAL - SEAM_23           # 2.442: B-local time of the portal
CAM_DX, CAM_DY = 150.0, 70.0         # the camera passes the visor above and right of the line
visor_src = exp_b.visor_src


def st_panel(t):
    """Source time of the photograph (reel t): real time, slowing to 15 % at the portal, then frozen."""
    u = min(max(t - SEAM_23, 0.0), P_LOCAL)
    return 720.9 + u - 0.85 * u * u / (2 * P_LOCAL)


LX = exp_a.o_counter_x()
VX = LX                              # the visor sits on the axis of the line
X0 = VX - visor_src(st_panel(PORTAL))[0] * K_P
PANEL = wl.standing_plane(X0, ZP, HP, 0.0, base_y=PB)


def visor_world(t):
    vx, vy, _, _ = visor_src(st_panel(t))
    return PANEL.point(vx * K_P, vy * K_P)


V_END = visor_world(PORTAL)
HV = -float(V_END[1])


def hole_g(t):
    if t < PORTAL - 0.46:
        return ease_expo_out(seg(t, PORTAL - 0.78, PORTAL - 0.46, lambda u: u))
    return 70.0 ** (seg(t, PORTAL - 0.46, PORTAL - 0.04, lambda u: u) ** 1.6)


def hole_path(t):
    vx, vy, rx, ry = visor_src(st_panel(t))
    g = hole_g(t)
    rx_, ry_ = rx * K_P * g, (ry * g + (rx - ry) * max(0.0, g - 1) / 69.0) * K_P
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(vx * K_P - rx_, vy * K_P - ry_, vx * K_P + rx_, vy * K_P + ry_))
    return p
