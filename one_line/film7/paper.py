"""S1 THE PAGE, S2 THE FLOOR, S3 THE VISOR — the paper world (world coordinates; page (x, y) = world (x, 0, -y)).
S1 is experiment A's editorial page. On the drop the page tilts into a floor, figures stand up along the line on
sixteenths, the camera settles into a low banking chase; the line S-bends north to the portal photograph, lifts
off the floor and flies into the rider's visor; the visor opens onto the black world (S4)."""
import math, functools
import v7
import numpy as np, skia
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
import cx, ol, wl
from ol import (PAPER, INK, RED, BEAT, ARCHIVO, PlanePath, PlaneImage, LinePath, line_items, fill, stroke, path_poly,
                seg, ease_io, ease_expo_out, ease_expo_in, clamp01, render, Cam)
from wl import PAGE, page_pt, set_type, mono_on
import exp_a
from exp_a import PH, SA, SZ, ONE_SIZE, ONE_X, ONE_BASE, LW, t_src
from tl import b, DROP, SEAM_23, PORTAL
import portal as po
import corridor as co
import page7, sky7, light7
import cam8
from comp7 import spring

PAPER_FOG = (PAPER, 9000.0, 2600.0)
LX = po.LX


# ------------------------------------------------------------------ the line (the whole of it, page to exit window)
@functools.lru_cache(maxsize=1)
def geometry():
    ts, pg = exp_a.contact()
    c_end = pg[-1]
    K = np.array([LX, c_end[1]])
    page = [np.array([x, 0.0, -y]) for x, y in pg] + [np.array([K[0], 0.0, -K[1]]),
                                                      np.array([LX, 0.0, -480.0]), np.array([LX, 0.0, 1400.0])]
    V = po.V_END
    tail = ol.catmull(np.array([(LX, 0, 1400), (LX, 0, 2600), (LX + 420, 0, 4800), (LX - 330, 0, 7200),
                                (LX + 60, 0, 9300), (LX + 10, -30, 10300), (V[0], -po.HV * 0.5, 11200),
                                (V[0], V[1], po.ZP)], float), 26)
    pts = np.vstack([np.array(page), tail[1:], np.array(co.corridor_pts())])
    lp = LinePath(pts, step=3.0)
    d = np.linalg.norm(np.diff(pg, axis=0), axis=1)
    s_bike = np.concatenate([[0], np.cumsum(d)])
    s_K = s_bike[-1] + abs(c_end[0] - LX)
    z = lp.pts[:, 2]
    i0 = int(np.argmax(lp.s >= s_K + (K[1] - 480)))
    s_V = float(lp.s[np.argmax(z >= po.ZP - 0.5)])
    iV = int(np.argmax(z >= po.ZP - 0.5))
    zs, ss = z[i0:iV + 1], lp.s[i0:iV + 1]
    s_floor_end = float(lp.s[np.argmax(z >= co.END_C[2] - 3.0)])
    xs_tail = tail[:, 0]; zs_tail = tail[:, 2]
    return dict(lp=lp, ts=ts, s_bike=s_bike, s_K=s_K, K=K, zs=np.maximum.accumulate(zs), ss=ss, s_V=s_V,
                s_floor_end=s_floor_end, tail_x=xs_tail, tail_z=zs_tail)


def line_x(z):
    g = geometry()
    return float(np.interp(z, g["tail_z"], g["tail_x"]))


def s_at_y(y):
    g = geometry()
    return g["s_K"] + (g["K"][1] - y)


_HZ = CubicHermiteSpline([DROP, 5.684, 6.5, SEAM_23, 8.3, 9.25], [1100.0, 3550.0, 6000.0, 8300.0, 10560.0, po.ZP],
                         [5176.0, 3000.0, 2900.0, 2600.0, 2200.0, 0.0])


def head_s(t):
    g = geometry()
    if t < b(1):
        return 0.0
    if t < b(6):
        return float(np.interp(t_src(t), g["ts"], g["s_bike"]))
    if t < b(7):
        return g["s_bike"][-1] + (s_at_y(480) - g["s_bike"][-1]) * ease_io((t - b(6)) / BEAT)
    if t < DROP:
        u = (t - b(7)) / (DROP - b(7))
        return s_at_y(480) + (s_at_y(-1100) - s_at_y(480)) * (u ** 2)
    if t < PORTAL:
        z = float(_HZ(min(t, 9.25)))
        return float(np.interp(z, g["zs"], g["ss"]))
    return co.head_after_portal(t, g["s_V"], g["s_floor_end"])


def head_page(t):
    p = geometry()["lp"].at(head_s(t))
    return np.array([p[0], -p[2]])


# ------------------------------------------------------------------ camera
def cam_A(t):
    """Experiment A's camera: top-down long lens over the page, tilting on the drop."""
    lp = geometry()["lp"]
    hp = head_page(min(t, DROP))
    tx = 540 + (450 - 540) * seg(t, b(1), b(6)) + (LX + 230 - 450) * seg(t, b(6), DROP)
    ty = exp_a.smin(1000.0 - 6 * t, hp[1] + 420.0)
    top = page_pt(tx, ty)
    k = seg(t, DROP - 0.04, DROP + 0.80, ease_io)
    pitch = 90 - 60 * k
    dist = 2400 + 240 * (1 - spring(t, 0.0, 0.75, 0.9)) - 650 * k      # S7: the camera lands on the page
    f0 = 2400 + 260 * seg(t, b(1), b(6)) - 260 * seg(t, b(6), DROP)
    f = f0 - (f0 - 1250) * k
    chase = lp.at(head_s(t) - 1150) + np.array([70, -60, 0])
    target = top * (1 - k) + chase * k
    c = wl.orbit(target, 0.0, pitch, dist, f, -2.5 * math.sin(math.pi * k))
    return c.pos, target, f, c.roll


_CZ = PchipInterpolator([5.40, 6.10, 6.70, SEAM_23, 7.926, 8.526, 9.156, 9.476, PORTAL + 0.01],
                        [700.0, 2300.0, 4300.0, 6800.0, 7950.0, 9250.0, 10200.0, 10850.0, po.ZP + 1.0])


# It2B: after the establishing hang, the chase starts with a dive on the beat (6.72) and decelerates into the portal
_CZ2 = PchipInterpolator([6.72, 7.00, 7.30, 7.70, 8.10, 8.526, 9.156, 9.476, PORTAL + 0.01],
                         [-1450.0, 1500.0, 3600.0, 6200.0, 8000.0, 9250.0, 10200.0, 10850.0, po.ZP + 1.0])


def cam_z(t):
    import cine7
    if cine7.on():
        return float(_CZ2(min(max(t, 6.72), PORTAL)))
    return float(_CZ(min(max(t, 5.40), PORTAL)))


def _xraw(t):
    z = cam_z(t)
    return 0.7 * line_x(z + 300) + 0.3 * line_x(z + 1000) + 40.0


def cam_chase(t):
    V = po.visor_world(t)
    z = cam_z(t)
    x = _xraw(t) + (V[0] + po.CAM_DX - _xraw(t)) * seg(t, 8.6, 9.6)
    y0 = -205.0 if sky7.active() else -280.0          # S7 It2: lower, so the world towers (monuments, cards)
    y = y0 - 20 * math.sin(t * 2.2) + (-po.HV - po.CAM_DY - y0) * seg(t, 8.3, 9.25)
    pos = np.array([x, y, z])
    za = z + 1500
    ahead = np.array([0.7 * line_x(za) + 0.3 * x, 0.0, za])
    tgt = ahead + (V - ahead) * seg(t, 8.25, 9.2)
    through = np.array([V[0] + po.CAM_DX, V[1] - po.CAM_DY, po.ZP + 1700.0])
    if t > PORTAL - 0.25:
        tgt = V + (through - V) * seg(t, PORTAL - 0.25, PORTAL)
    h = 0.05
    acc = (_xraw(t + h) - 2 * _xraw(t) + _xraw(t - h)) / (h * h)
    roll = float(np.clip(-acc * 0.004, -12, 12)) * (1 - seg(t, 8.6, 9.2))
    if cam8.on():                                      # Phase 3: a smoothed, soft-limited bank (no roll steps / jitter)
        accs = cam8.gsmooth(lambda x: (_xraw(x + h) - 2 * _xraw(x) + _xraw(x - h)) / (h * h), t, 0.26)
        roll = cam8.soft(-accs * 0.004, 9.0) * (1 - seg(t, 8.6, 9.2))
    f = 1000 + 260 * seg(t, 8.2, 9.15) - 420 * seg(t, 9.2, PORTAL, ease_expo_in)
    if v7.on("chase", "ARC"):
        # Iteration 4 experiment X4: the approach to the SPEED plate and FIG. 10 is taken off-axis (an arc out to the
        # left and back, a lower lens height, a lean into the arc) so the two planes slide against each other in depth
        # and square up only for the portal; zero offset and zero velocity at both ends (sin^2).
        u = seg(t, 8.10, 9.50)
        b_ = math.sin(math.pi * u) ** 2
        pos = pos + np.array([-360.0 * b_, 60.0 * b_, 0.0])
        tgt = tgt + np.array([70.0 * b_, 0.0, 0.0])
        roll = roll + 4.0 * b_
    return pos, tgt, f, roll


T_EST = (DROP - 0.04, 5.25, 5.80, 6.40, 6.72, 7.00, 7.30)


DROP_BLEND = 0.30       # Phase 3: kept (a longer blend pushed the tilt peak 0.16 s off the drop beat)
TRK = 1.0 if v7.V.get("fold", "2C") == "2C" else 0.0    # It2C: a lateral truck right-to-left while the page rises


@functools.lru_cache(maxsize=1)
def _est_keys():
    """It2B THE FOLD, witnessed: from the top-down page the camera cranes up and back and tilts to the horizon,
    hangs (decelerating) while the far end of the page stands up behind the world, then dives on the beat into the
    chase. Keys: the page view at the drop, three establishing poses, the dive, two chase poses."""
    a = cam_A(T_EST[0])
    if cam8.on():
        # Phase 3: pos and target leave the page together (no image spin while looking straight down), then ONE
        # right-to-left truck that decelerates all the way into the dive (2C went out to x 1557 and back by 6.4).
        keys = [(a[0], a[1], a[2], a[3]),
                (np.array([900.0, -2150.0, -700.0]), np.array([780.0, 0.0, 3400.0]), 1050.0, -1.5),
                (np.array([700.0, -1350.0, -1900.0]), np.array([470.0, -900.0, 13000.0]), 840.0, -1.6),
                (np.array([400.0, -1380.0, -760.0]), np.array([370.0, -3500.0, 16000.0]), 800.0, -0.8),
                (np.array([318.0, -1180.0, -380.0]), np.array([305.0, -2400.0, 15000.0]), 810.0, 0.3)]
        for tt in T_EST[5:]:
            c = cam_chase(tt)
            keys.append((c[0], c[1], c[2], c[3]))
        P = PchipInterpolator(T_EST, np.array([k[0] for k in keys]), axis=0)
        G = PchipInterpolator(T_EST, np.array([k[1] for k in keys]), axis=0)
        F = PchipInterpolator(T_EST, [k[2] for k in keys])
        R = PchipInterpolator(T_EST, [k[3] for k in keys])
        return P, G, F, R
    keys = [(a[0], a[1], a[2], a[3]),
            (np.array([420.0 + 1150 * TRK, -2150.0, -700.0]), np.array([320.0 + 520 * TRK, 0.0, 3400.0]), 1050.0, -1.5),
            (np.array([300.0 + 520 * TRK, -1350.0, -1900.0]), np.array([260.0 + 260 * TRK, -900.0, 13000.0]), 840.0, -1.0 - 1.0 * TRK),
            (np.array([262.0 + 40 * TRK, -1380.0, -760.0]), np.array([260.0 + 90 * TRK, -3500.0, 16000.0]), 800.0, -0.4 * TRK),     # crane forward + up:
            (np.array([268.0 + 60 * TRK, -1180.0, -380.0]), np.array([262.0 + 50 * TRK, -2400.0, 15000.0]), 810.0, 0.5)]    # the wall takes over
    for tt in T_EST[5:]:
        c = cam_chase(tt)
        keys.append((c[0], c[1], c[2], c[3]))
    P = PchipInterpolator(T_EST, np.array([k[0] for k in keys]), axis=0)
    G = PchipInterpolator(T_EST, np.array([k[1] for k in keys]), axis=0)
    F = PchipInterpolator(T_EST, [k[2] for k in keys])
    R = PchipInterpolator(T_EST, [k[3] for k in keys])
    return P, G, F, R


def camera(t):
    import cine7
    if cine7.on() and t >= T_EST[0]:
        if t >= T_EST[-1]:
            p, g, f, r = cam_chase(t)
        else:
            P, G, F, R = _est_keys()
            p, g, f, r = P(t), G(t), float(F(t)), float(R(t))
            w = seg(t, T_EST[0], T_EST[0] + (DROP_BLEND if cam8.on() else 0.30), ease_io)   # leave the page view
            if w < 1:
                a = cam_A(t)
                p, g = a[0] * (1 - w) + p * w, a[1] * (1 - w) + g * w
                f, r = a[2] * (1 - w) + f * w, a[3] * (1 - w) + r * w
        return Cam.look(p, g, r, f)
    if t < 5.40:
        p, g, f, r = cam_A(t)
    elif t > 6.10:
        p, g, f, r = cam_chase(t)
    else:
        w = seg(t, 5.40, 6.10, ease_io)
        a, c_ = cam_A(t), cam_chase(t)
        p, g = a[0] * (1 - w) + c_[0] * w, a[1] * (1 - w) + c_[1] * w
        f, r = a[2] * (1 - w) + c_[2] * w, a[3] * (1 - w) + c_[3] * w
    return Cam.look(p, g, r, f)


# ------------------------------------------------------------------ figures standing along the line
FIG_K = 1.25
FIGS = [  # side, z of the bottom edge, width, clip (a, z, src)
    (1, 1650, 1000, (279.2, 281.6, 280.30)),
    (1, 3100, 950, (617.6, 622.0, 619.40)),
    (1, 4500, 1000, (666.0, 674.0, 667.00)),
    (-1, 5000, 1000, (630.0, 636.0, 632.00)),
    (1, 6200, 950, (753.4, 754.6, 753.50)),
    (-1, 7000, 1050, (244.0, 248.6, 245.60)),
    (1, 8200, 950, (127.6, 131.2, 129.00)),
    (-1, 9000, 1000, (449.4, 450.0, 449.40)),
]


@functools.lru_cache(maxsize=1)
def fig_times():
    out = []
    q = BEAT / 4
    tt = np.arange(5.4, PORTAL, 1 / 60)
    zz = np.array([cam_z(x) for x in tt])
    for i, (side, zb, w, clip) in enumerate(FIGS):
        if i < 4:
            out.append(DROP + 0.15 + i * q)
        else:
            k = int(np.argmax(zz >= zb - 3900))
            out.append(math.ceil(tt[k] / q) * q)
    return out


def fig_rect(i):
    side, zb, w, clip = FIGS[i]
    w = w * FIG_K
    h = w * 268 / 640
    lxz = line_x(zb)
    x = lxz + 380 if side > 0 else lxz - 380 - w
    return x, -zb, w, h


def figure_items(t):
    items = []
    for i, (side, zb, w, clip) in enumerate(FIGS):
        tu = fig_times()[i]
        th = page7.fig_theta(i, t, tu)                           # S7: a spring each (overshoot, settle)
        x, yb, w, h = fig_rect(i)
        hp = wl.hinge_plane(yb, th)
        fa, fz, fst = cam8.footage(clip[0], clip[1], clip[2], 0.9, t - tu, PORTAL - tu)     # Phase 3C: no freeze
        fr = ol.grade_red(ol.frame(fa, fz, fst))
        items.append(PlaneImage(hp, fr, (x, yb - h, w, h), order=-11))
        items += page7.mount(hp, (x, yb - h, w, h), -11)
        items += page7.callout_items(hp, (x, yb - h, w, h), i, t, tu, clip[2])
        items.append(wl.crop_marks(hp, (x, yb - h, w, h), INK, 0.9, order=-11.5))
        items.append(mono_on(hp, f"FIG. {i + 2}  SRC {ol.tc(clip[2])}", x, yb + 28, 19, INK, 0.9, order=-11.5))
        if th > 1:
            hh = h * max(0.0, math.sin(math.radians(min(th, 90.0))))
            if sky7.long_shadows():          # S7 It2: the low sun projects the card (and its callout) down the floor
                items.append(sky7.figure_shadow(hp, (x, yb - h, w, h)))
            else:
                items.append(wl.shadow_item(wl.standing_plane(x, -yb, hh), w, hh, alpha=0.06 * th / 90))
    return items


# ------------------------------------------------------------------ the scene
def paper_items(t):
    g = geometry()
    lp, K = g["lp"], g["K"]
    gy0 = sky7.FOLD_Y if sky7.fold() else -40000     # D/E: the page beyond the crease has folded up into the sky
    items = [page7.ground()] + page7.floorize(wl.grid_items(alpha=0.9 * seg(t, 0.0, 0.45), width=1.8, y0=gy0))
    # FIG. 1: the photograph the rider draws the line in
    st = t_src(t)
    if t < DROP + 1.6:
        img = ol.grade_red(ol.frame(SA, SZ, st), keep=0.25)      # on the page, the line owns the red
        items.append(PlaneImage(PAGE, img, PH, order=300))
        bike = exp_a.bike_rgba(st, img) if (b(1) <= t and st < 669.0) else None
        if bike is not None:
            items.append(PlaneImage(PAGE, bike, PH, order=-2.5))
        items.append(wl.crop_marks(PAGE, PH, INK, 0.9, order=-3))
        if t < DROP + 0.2:
            items += page7.mount_items(t)
            items += page7.loupe_items(t, lp, head_s, head_page, img, None)   # the lens sees the line through the bike
            items += page7.inset_items(t, lp, head_s)
    items += page7.one_items(t)                                  # S7: letter by letter out of a slot
    hp_line = wl.hinge_plane(-330, 90 * spring(t, DROP, 1.7, 0.5))
    it2, box2 = set_type(hp_line, "LINE", LX + 70, -330, ONE_SIZE, INK, 900, 62, order=-12)
    items.append(it2)
    items.append(PlanePath(hp_line, path_poly(ol.rect_poly(box2[0] + box2[2] + 40, -330 - 92, 92, 92)), fill(RED), order=-12))
    # TRAJECTORY, set on the floor as a spine beside the line (read during the tilt)
    path, w, cap, _ = ol.text_path("TRAJECTORY", ARCHIVO, 520.0, 900, 62)
    m = skia.Matrix(); m.setRotate(-90); m.postTranslate(float(LX - 80), -1550.0)
    tp = skia.Path(); path.transform(m, tp)
    items.append(PlanePath(PAGE, tp, fill(INK), order=380))
    items.append(mono_on(PAGE, "B / SPATIAL", LX - 80 - cap, -1500, 20, INK, 0.9, order=379))
    items += figure_items(t)
    if DROP - 0.3 < t:
        items += page7.echo_items(t, head_s, float(camera(t).pos[2]))
    # editorial furniture
    for txt, x, y, al, a0 in [("ONE LINE", 72, 72, 1.0, 0.0), ("A STUDY OF ONE TRAJECTORY", 72, 106, 0.55, 0.15)]:
        items.append(mono_on(PAGE, txt, x, y, 24, INK, al, chars=(t - a0) * 40))
    items.append(mono_on(PAGE, "A / EDITORIAL", 1008, 72, 24, INK, 1.0, anchor=(1, 0), chars=(t - 0.1) * 40))
    items.append(mono_on(PAGE, "FIG. 1  REAR TYRE CONTACT PATCH, TRACKED FRAME BY FRAME", 72, page7.CAPTION_Y, 20, INK,
                         0.9, chars=(t - 0.3) * 70))
    items.append(mono_on(PAGE, f"SRC {ol.tc(665.30)} — {ol.tc(668.90)}   24 FPS   1.18x", 72, page7.CAPTION_Y + 30, 20, INK,
                         0.55, chars=(t - 0.45) * 70))
    # the portal photograph
    if t > DROP:
        stp = po.st_panel(t)
        pimg = ol.grade_red(ol.frame(*po.CLIP_P, stp))
        items.append(PlaneImage(po.PANEL, pimg, (0, 0, po.WP, po.HP), order=0))
        items.append(wl.crop_marks(po.PANEL, (0, 0, po.WP, po.HP), INK, 0.9, order=-1))
        pct = max(15, int(round(100 * (1 - 0.85 * clamp01((t - SEAM_23) / po.P_LOCAL)))))
        items.append(mono_on(po.PANEL, f"FIG. 10  SRC {ol.tc(stp)}   {pct}% SPEED", 0, po.HP + 30, 22, INK, 0.9, order=-1))
        if sky7.long_shadows():
            sp = sky7.cast(po.PANEL, sky7.rect_path(0, 0, po.WP, po.HP), alpha=0.13, blur=6.0)
            if sp is not None:
                items.append(sp)
        else:
            items.append(wl.shadow_item(po.PANEL, po.WP, po.HP, alpha=0.07))
        if SEAM_23 + 0.9 < t < PORTAL - 0.4:
            vx, vy, rx, ry = po.visor_src(stp)
            a = ease_expo_out((t - SEAM_23 - 0.9) / 0.3)
            p = skia.Path(); r = 80 * a
            for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
                cxp, cyp = vx * po.K_P + sx * r, vy * po.K_P + sy * r * 0.7
                p.moveTo(cxp, cyp); p.lineTo(cxp - sx * 22, cyp); p.moveTo(cxp, cyp); p.lineTo(cxp, cyp - sy * 22)
            items.append(PlanePath(po.PANEL, p, stroke(PAPER, 3.0), order=-2))
            items.append(mono_on(po.PANEL, "VISOR", vx * po.K_P + r + 14, vy * po.K_P - 8, 20, PAPER, 0.95,
                                 chars=(t - SEAM_23 - 1.0) * 30, order=-2))
    # the line
    sh = min(head_s(t), g["s_V"])
    if t >= b(1):
        lw_ = LW if t < DROP + 1 else 12.0
        items += line_items(lp, 0.0, sh, lw_, RED, normals=(0, -1, 0), chunk=220.0, order=-2)
        items += light7.sheen_items(lp, max(0.0, sh - 9000), sh, lw_, (0, -1, 0), -2)
        if t < DROP + 0.1:
            hp = head_page(t)
            r_ = 11 * ease_expo_out((t - b(1)) / 0.15)
            dot = skia.Path(); dot.addCircle(float(hp[0]), float(hp[1]), float(r_))
            items.append(PlanePath(PAGE, dot, fill(RED), order=-4))
    for k in (2, 3, 4, 5):
        tb = b(k)
        if t >= tb and t < DROP + 1.6:
            sb = head_s(tb)
            p = lp.at(sb); tg = lp.tangent(sb)
            p2 = np.array([p[0], -p[2]]); t2 = np.array([tg[0], -tg[2]]); t2 /= np.linalg.norm(t2) + 1e-9
            items.append(wl.tick_items(PAGE, p2, t2, length=46 * ease_expo_out((t - tb) / 0.18), width=2.6, col=INK, order=-8))
            nrm = np.array([-t2[1], t2[0]])
            if nrm[1] < 0:
                nrm = -nrm
            lab = p2 + nrm * 44
            items.append(mono_on(PAGE, ol.tc(t_src(tb)), lab[0], lab[1], 19, INK, 0.95, anchor=(0.5, 0),
                                 chars=(t - tb) * 60, order=-8))
    if t >= b(6) + 0.2:
        a_ = ease_expo_out((t - b(6) - 0.2) / 0.2)
        sq = skia.Path(); sq.addRect(skia.Rect.MakeXYWH(float(K[0] + 6), float(K[1] - 40), 34 * a_, 34 * a_))
        items.append(PlanePath(PAGE, sq, stroke(INK, 2.2), order=-8))
        items.append(mono_on(PAGE, "90°", K[0] + 52, K[1] - 34, 20, INK, 1.0, chars=(t - b(6) - 0.2) * 30, order=-8))
    return items


def _frame(t):
    cam = camera(t)
    paper = sky7.render_paper(cam, paper_items(t), PAPER_FOG, t) if t > DROP - 0.1 else render(cam, paper_items(t), PAPER, fog=PAPER_FOG)
    if t < PORTAL - 0.8 or po.hole_g(t) <= 0.0:
        return paper
    g = geometry()
    import corridor_frame
    black = corridor_frame.render_black(cam, co.black_items(t, g["lp"], g["s_V"] + 400, max(0.0, g["s_V"] - 2600),
                                                            g["s_floor_end"]))
    m = render(cam, [PlanePath(po.PANEL, po.hole_path(t), fill((1, 1, 1)), fog=False)], (0, 0, 0))[..., 0]
    import cv2
    m = cv2.GaussianBlur(m, (0, 0), (1.2 + 0.12 * po.hole_g(t)) * cx.S)[..., None]
    return paper * (1 - m) + black * m


def frame(t):
    if t < 0.9:                                   # the letters rise fast: a short shutter keeps them solid
        return ol.mblur(_frame, t, n=5, shutter=0.4 / 30)
    if t < DROP - 0.04:
        return _frame(t)
    if PORTAL - 0.45 < t or DROP - 0.04 < t < DROP + 0.5:
        n = 12
    elif v7.on("chase", "ARC") and 8.05 < t < 9.55:   # X4: the lateral arc needs denser samples (no strobed line)
        n = 16
    elif 6.65 < t < 7.75:                         # It2B: the dive
        n = 10
    elif t < DROP + 1.0 or t > PORTAL - 0.8:
        n = 9
    else:
        n = 5
    return ol.mblur(_frame, t, n=n, shutter=0.5 / 30)


sky7.PLAN_FN[0] = (line_x, lambda t: float(_HZ(min(max(t, DROP), 9.25))))      # It2B: the wall's plan follows the head
