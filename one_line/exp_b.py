"""EXPERIMENT B — THE SPATIAL DIVE.
The page has become a floor. A low chase follows the red line across it (over the word TRAJECTORY, set on the
floor), banking like a rider; one photograph stands at the end of the page: the head-on rider (12:00.9).
The footage slows down, the camera lines up on his visor, the line lifts off the floor and flies into it.
The visor opens: a hole in the photograph through which a second, black world is visible. The camera goes
through. Inside: a corridor whose walls are footage (twelve moments, each a panel, each labelled with its
source time), the line on the floor, the camera banking through an S. The corridor ends in a portrait
window; the camera cranes up to it, the line climbs it and splits it into two moments in time."""
import os, json, math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (PAPER, INK, BLACK, RED, RULE, BEAT, SONG_DROP, ARCHIVO, PlanePath, PlaneImage, LinePath, Plane,
                line_items, fill, stroke, path_poly, seg, ease_io, ease_expo_out, ease_expo_in, clamp01, render, Cam)
from wl import PAGE, set_type, mono_on

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "graphics")
NAME = "B_spatial_dive"
S0 = SONG_DROP + 2 * BEAT            # song 12.967
DUR = 10 * BEAT                      # 6.105 s (ends on the bar line, song 19.07)
P = 4 * BEAT                         # the portal: 2.442
GRAIN = 0.02
PAPER_FOG = (PAPER, 9000.0, 2600.0)
BLACK_FOG = (BLACK, 3400.0, 700.0)
PAPER_ON_BLACK = np.array([0.93, 0.925, 0.9])

# ------------------------------------------------------------------ the portal photograph
ZP = 5200.0                          # the photograph stands across the page at z = ZP
WP = 1500.0
HP = WP * 268 / 640
PB = -120.0                          # its bottom edge floats 120 above the page
CLIP_P = (719.0, 724.4)


@functools.lru_cache(maxsize=1)
def helmet():
    return [tuple(r) for r in json.load(open(os.path.join(G, "trk720_helmet.json")))]


def st_panel(t):
    """Source time of the portal photograph: real time, slowing to 15 % speed at the portal, then frozen."""
    u = min(max(t, 0.0), P)
    return 720.9 + u - 0.85 * u * u / (2 * P)


def visor_src(st):
    x, y, w, h = cx.interp_track(helmet(), st)
    return x - 0.05 * w, y + 0.18 * h, 0.30 * w, 0.17 * h


K_P = WP / 640.0
X0 = -visor_src(st_panel(P))[0] * K_P            # so that the visor sits at world x = 0 at the portal
PANEL = wl.standing_plane(X0, ZP, HP, 0.0, base_y=PB)


def visor_world(t):
    vx, vy, _, _ = visor_src(st_panel(t))
    return PANEL.point(vx * K_P, vy * K_P)


HV = -float(visor_world(P)[1])                    # height of the visor above the page


def hole_g(t):
    """Opening of the visor hole: 0 = closed, 1 = the visor itself, then it expands past the frame."""
    if t < P - 0.46:
        return ease_expo_out(seg(t, P - 0.78, P - 0.46, lambda u: u))
    return 70.0 ** (seg(t, P - 0.46, P - 0.04, lambda u: u) ** 1.6)      # opens at a constant zoom ratio


def hole_path(t):
    vx, vy, rx, ry = visor_src(st_panel(t))
    g = hole_g(t)
    rx_, ry_ = rx * K_P * g, (ry * g + (rx - ry) * max(0.0, g - 1) / 69.0) * K_P
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(vx * K_P - rx_, vy * K_P - ry_, vx * K_P + rx_, vy * K_P + ry_))
    return p


# ------------------------------------------------------------------ the black corridor
def heading(s):
    return -50 * seg(s, 900, 3500) + 100 * seg(s, 3500, 7100) - 50 * seg(s, 7100, 8900)


S_END = 10400.0


@functools.lru_cache(maxsize=1)
def corridor():
    ss = np.arange(0, S_END + 1e-6, 10.0)
    ps = np.radians([heading(s) for s in ss])
    x = np.concatenate([[0], np.cumsum(np.sin(ps[:-1]) * 10)])
    z = ZP + np.concatenate([[0], np.cumsum(np.cos(ps[:-1]) * 10)])
    return ss, x, z, ps


def C(s, y=0.0):
    ss, x, z, ps = corridor()
    return np.array([np.interp(s, ss, x), y, np.interp(s, ss, z)])


def right_of(s):
    a = math.radians(heading(s))
    return np.array([math.cos(a), 0.0, -math.sin(a)])


def fwd_of(s):
    a = math.radians(heading(s))
    return np.array([math.sin(a), 0.0, math.cos(a)])


END_C = C(S_END)
EXIT_W, EXIT_H = 1080.0, 1920.0
EXIT = Plane(END_C + np.array([-EXIT_W / 2, -EXIT_H, 0.0]), (1, 0, 0), (0, 1, 0))      # facing back down the corridor

# ------------------------------------------------------------------ the line
@functools.lru_cache(maxsize=1)
def geometry():
    V = visor_world(P)
    paper = np.array([(330, 0, -3200), (330, 0, -1400), (-190, 0, 700), (170, 0, 2300), (40, -10, 3300),
                      (0, -HV * 0.5, 4300), (V[0], V[1], ZP)], float)
    pts = list(ol.catmull(paper, 24))
    for s in np.arange(60, S_END - 40, 30.0):
        y = -HV + (HV - 3) * ease_io(seg(s, 300, 2300, lambda u: u))
        pts.append(C(s, y))
    # up the exit window, through its centre
    for h in np.linspace(3, EXIT_H - 40, 60):
        pts.append(END_C + np.array([0.0, -h, -2.0]))
    lp = LinePath(np.array(pts), step=4.0)
    z = lp.pts[:, 2]
    s_portal = float(lp.s[np.argmax(z >= ZP - 0.5)])
    s_floor_end = float(lp.s[np.argmax((lp.pts[:, 2] >= END_C[2] - 3.0))])
    return lp, s_portal, s_floor_end


# ------------------------------------------------------------------ camera
_DK = PchipInterpolator([0.0, 0.6, 1.2, 1.83, 2.15, P], [5200.0, 4050.0, 2750.0, 1800.0, 1150.0, 0.0])
_XK = PchipInterpolator([0.0, 0.7, 1.3, 1.83, P], [430.0, 150.0, -230.0, -15.0, 0.0])
_SK = PchipInterpolator([P, P + 0.5, P + 1.4, P + 2.3, P + 2.95, DUR + 0.2],
                        [0.0, 2150.0, 4950.0, 7600.0, 8950.0, 9420.0])


CAM_DX, CAM_DY = 150.0, 70.0        # the camera passes the visor above and right of the line


def cam_paper(t):
    V = visor_world(t)
    z = ZP - float(_DK(t))
    x = float(_XK(t)) + (V[0] + CAM_DX) * seg(t, 1.5, P)
    y = -170 - 20 * math.sin(t * 2.2) + (-(HV) - CAM_DY + 170) * seg(t, 0.95, 1.9)
    pos = np.array([x, y, z])
    ahead = np.array([float(_XK(min(t + 0.55, P))) * 0.6, 0.0, z + 1600.0])
    through = np.array([V[0], V[1], ZP + 1500.0])
    w = seg(t, 0.85, 1.85)
    tgt = ahead * (1 - w) + V * w
    if t >= P - 0.25:
        tgt = V + (through + np.array([CAM_DX, -CAM_DY, 200.0]) - V) * seg(t, P - 0.25, P)
    acc = (float(_XK(t + 0.05)) - 2 * float(_XK(t)) + float(_XK(t - 0.05))) / 0.0025 if 0.05 < t < P - 0.05 else 0.0
    roll = float(np.clip(-acc * 0.0042, -11, 11)) * (1 - seg(t, 1.5, 1.9))
    f = 900 + 260 * seg(t, 0.9, 1.83) - 420 * seg(t, 1.85, P, ease_expo_in)
    return Cam.look(pos, tgt, roll, f)


def cam_black(t):
    s = float(_SK(t))
    side = CAM_DX
    y = -HV - CAM_DY + (HV + CAM_DY - 300) * seg(t, P, P + 0.9) + (300 - EXIT_H / 2) * seg(t, P + 2.35, DUR - 0.1)
    pos = C(s, y) + right_of(s) * side
    look = C(min(s + 1200, S_END), -190.0) + right_of(s) * side * 0.4
    through = np.array([CAM_DX, -HV - CAM_DY, ZP + 1700.0])
    look = through + (look - through) * seg(t, P, P + 0.55)
    w2 = seg(t, P + 2.3, DUR - 0.15)
    centre = EXIT.point(EXIT_W / 2, EXIT_H / 2)
    look = look * (1 - w2) + centre * w2
    roll = 0.95 * (heading(s + 900) - heading(s + 100)) * (1 - w2)
    f = 420 + 480 * seg(t, P, P + 0.6) + 100 * seg(t, P + 2.3, DUR - 0.1)
    return Cam.look(pos, look, roll, f)


def camera(t):
    return cam_paper(t) if t < P else cam_black(t)


# ------------------------------------------------------------------ worlds
WALL_CLIPS = [(488.0, 490.6, 488.4), (630.0, 636.0, 632.4), (244.0, 248.6, 245.2), (43.6, 48.4, 45.6),
              (666.0, 674.0, 669.6), (753.4, 754.6, 753.5), (617.6, 622.0, 619.3), (649.6, 650.6, 649.7),
              (449.4, 450.0, 449.4), (127.6, 131.2, 129.0), (279.2, 281.6, 280.6), (509.6, 510.6, 509.8)]
WALL_W = 1180.0
WALL_H = WALL_W * 268 / 640
WALL_OFF = 640.0
WALL_BASE = -40.0


@functools.lru_cache(maxsize=1)
def walls():
    out = []
    k = 0
    for i, sa in enumerate(np.arange(500.0, 8900.0, WALL_W + 60)):
        sb = sa + WALL_W
        for side in (-1, 1):
            A = C(sa) + right_of(sa) * WALL_OFF * side
            B = C(sb) + right_of(sb) * WALL_OFF * side
            if side < 0:
                o, d = A, B - A
            else:
                o, d = B, A - B
            w = float(np.linalg.norm(d))
            ex = d / w
            pl = Plane(o + np.array([0, WALL_BASE - WALL_H, 0]), ex, (0, 1, 0))
            out.append((pl, w, WALL_CLIPS[k % len(WALL_CLIPS)], (sa + sb) / 2, side))
            k += 1
    return out


def grade_black(img):
    return ol.grade_red(img, mono_tone=(0.93, 0.92, 0.89), contrast=1.2, lift=-0.04)


def paper_items(t):
    lp, s_portal, _ = geometry()
    items = wl.grid_items(alpha=0.9, width=1.8)
    # TRAJECTORY, set on the floor, reading along the direction of travel
    path, w, cap, _ = ol.text_path("TRAJECTORY", ARCHIVO, 520.0, 900, 62)
    m = skia.Matrix(); m.setRotate(-90); m.postTranslate(-60.0, -700.0)
    tp = skia.Path(); path.transform(m, tp)
    items.append(PlanePath(PAGE, tp, fill(INK), order=380))
    items.append(mono_on(PAGE, "B / SPATIAL — THE LINE LEAVES THE PAGE", -40, -640, 22, INK, 0.9, order=379))
    # the photograph
    img = ol.grade_red(ol.frame(*CLIP_P, st_panel(t)))
    items.append(PlaneImage(PANEL, img, (0, 0, WP, HP), order=0))
    items.append(wl.crop_marks(PANEL, (0, 0, WP, HP), INK, 0.9, order=-1))
    items.append(mono_on(PANEL, f"FIG. 5  SRC {ol.tc(st_panel(t))}   {max(15, int(round(100 * (1 - 0.85 * min(t, P) / P))))}% SPEED",
                         0, HP + 30, 22, INK, 0.9, order=-1))
    items.append(wl.shadow_item(PANEL, WP, HP, alpha=0.07))
    # the visor, measured
    if 0.9 < t < P - 0.4:
        vx, vy, rx, ry = visor_src(st_panel(t))
        a = ease_expo_out((t - 0.9) / 0.3)
        p = skia.Path()
        r = 80 * a
        for sx, sy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            cxp, cyp = vx * K_P + sx * r, vy * K_P + sy * r * 0.7
            p.moveTo(cxp, cyp); p.lineTo(cxp - sx * 22, cyp); p.moveTo(cxp, cyp); p.lineTo(cxp, cyp - sy * 22)
        items.append(PlanePath(PANEL, p, stroke(PAPER, 3.0), order=-2))
        items.append(mono_on(PANEL, "VISOR", vx * K_P + r + 14, vy * K_P - 8, 20, PAPER, 0.95,
                             chars=(t - 1.0) * 30, order=-2))
    # photographs further out for parallax
    for (a_, z_, st_, x, zz, w) in [(617.6, 622.0, 619.0, -2500, 2600, 1100), (630.0, 636.0, 633.0, 1700, 3700, 950),
                                     (279.2, 281.6, 280.4, -3300, 8200, 1500), (488.0, 490.6, 489.0, 2200, 9800, 1500)]:
        h = w * 268 / 640
        pl = wl.standing_plane(x, zz, h, 0.0, base_y=-60)
        items += wl.panel_items(pl, ol.grade_red(ol.frame(a_, z_, st_ + t * 0.8)), w, h, shadow_alpha=0.06, order=0)
        items.append(wl.crop_marks(pl, (0, 0, w, h), INK, 0.8, order=-1))
    # the line, up to the photograph
    items += line_items(lp, 0.0, s_portal, 12.0, RED, normals=(0, -1, 0), chunk=200.0, order=-3)
    return items


def black_items(t):
    lp, s_portal, s_floor_end = geometry()
    items = wl.grid_items(alpha=1.0, width=1.6, col=np.array([0.16, 0.16, 0.155]), y0=-(ZP + 12000), y1=-ZP)
    stc = max(0.0, t - P)
    for pl, w, (a_, z_, st_), sc, side in walls():
        img = grade_black(ol.frame(a_, z_, min(z_, st_ + stc * 0.85)))
        rect = wl.cover_rect(640, 268, w, WALL_H)
        items.append(PlaneImage(pl, img, rect, clip=path_poly(ol.rect_poly(0, 0, w, WALL_H)), order=0))
        items.append(mono_on(pl, f"SRC {ol.tc(st_ + stc * 0.85)}", 0, WALL_H + 26, 20, PAPER_ON_BLACK, 0.75, order=-1))
        tk = skia.Path(); tk.moveTo(0, -30); tk.lineTo(0, WALL_H + 60)
        items.append(PlanePath(pl, tk, stroke(PAPER_ON_BLACK, 2.0, 0.5), order=-1))
    # the exit window: one rider, then two moments of him, split by the line
    s_head = head_s(t)
    climb = clamp01((s_head - s_floor_end) / (EXIT_H - 40))
    left = grade_black(ol.frame(112.0, 116.8, 112.6 + stc * 0.9))
    rect = wl.cover_rect(640, 268, EXIT_W, EXIT_H, 0.52, 0.5)
    items.append(PlaneImage(EXIT, left, rect, clip=path_poly(ol.rect_poly(0, 0, EXIT_W, EXIT_H)), order=2))
    if climb > 0.98:
        right = grade_black(ol.frame(112.0, 116.8, 116.0 + stc * 0.2))
        rect2 = wl.cover_rect(640, 268, EXIT_W, EXIT_H, 0.56, 0.5, zoom=1.08)
        items.append(PlaneImage(EXIT, right, rect2, clip=path_poly(ol.rect_poly(EXIT_W / 2, 0, EXIT_W / 2, EXIT_H)), order=1))
        items.append(mono_on(EXIT, f"SRC {ol.tc(112.6 + stc * 0.9)}", 40, EXIT_H - 70, 22, PAPER_ON_BLACK, 0.9, order=0.5))
        items.append(mono_on(EXIT, f"SRC {ol.tc(116.0 + stc * 0.2)}", EXIT_W - 40, EXIT_H - 70, 22, PAPER_ON_BLACK, 0.9,
                             anchor=(1, 0), order=0.5))
    # the line: glow + core
    s0 = max(0.0, s_portal - 2600)
    sf = min(s_head, s_floor_end)
    items += line_items(lp, s0, sf, 26.0, RED, normals=(0, -1, 0), chunk=260.0, order=-3, alpha=0.3, blur=10)
    items += line_items(lp, s0, sf, 12.0, RED, normals=(0, -1, 0), chunk=260.0, order=-4)
    if s_head > s_floor_end:            # up the exit window: a ribbon lying on the window
        items += line_items(lp, s_floor_end - 2, s_head, 12.0, RED, normals=(0, 0, 1), chunk=200.0, order=-4)
    return items


def head_s(t):
    """The line is already drawn ahead of the camera; in the corridor it is drawn 1400 ahead, at the end it
    climbs the exit window."""
    lp, s_portal, s_floor_end = geometry()
    if t < P:
        return s_portal
    s_c = float(_SK(t))
    base = s_portal + s_c + 1500
    climb_t = seg(t, P + 2.45, P + 3.25, ease_io)
    return min(base, s_floor_end) + climb_t * (EXIT_H - 40)


def _frame(t):
    cam = camera(t)
    if t >= P:
        return render(cam, black_items(t), BLACK, fog=BLACK_FOG)
    paper = render(cam, paper_items(t), PAPER, fog=PAPER_FOG)
    if hole_g(t) <= 0.0:
        return paper
    black = render(cam, black_items(t), BLACK, fog=BLACK_FOG)
    m = render(cam, [PlanePath(PANEL, hole_path(t), fill((1, 1, 1)), fog=False)], (0, 0, 0))[..., 0]
    import cv2
    sig = (1.2 + 0.12 * hole_g(t)) * cx.S                  # the iris edge softens as it opens
    m = cv2.GaussianBlur(m, (0, 0), sig)[..., None]
    return paper * (1 - m) + black * m


def frame(t, ctx=None):
    n = 12 if P - 0.45 < t < P + 0.1 else (7 if P - 0.8 < t < P + 1.1 else 4)
    return ol.mblur(_frame, t, n=n, shutter=0.5 / 30)


# ------------------------------------------------------------------ sound
def sound(path):
    s = cx.Sound(DUR, S0)
    A = cx.A
    s.eng(0.0, 720.9, 1.3, -13)
    s.eng(1.25, 722.15, P - 1.25, -15, speed=0.62)          # the slow motion, pitched down
    s.fx(0.95, A.tick(0.06, seed=210), -16)                 # the visor is measured
    s.fx(0.98, A.ping(0.45, f=2349, seed=211), -24)
    s.fx(P - 0.95, A.riser(0.95, seed=212), -10)
    s.fx(P - 0.5, A.reverse_impact(0.5, seed=213), -11)
    s.fx(P - 0.32, A.whoosh(0.36, seed=214, pan_from=0.0, pan_to=0.0), -10)
    s.fx(P, A.sub_impact(1.6, seed=215), -3)
    s.fx(P, A.crack(0.3, seed=216), -14)
    s.fx(P + 0.01, A.ping(0.9, f=1319, seed=217), -20)
    s.eng(P, 112.6, DUR - P, -16)
    # each wall panel passes the camera: a doppler whoosh panned to its side
    ts = np.linspace(P, DUR, 400)
    sc = _SK(ts)
    for i, (pl, w, clip, smid, side) in enumerate(walls()):
        if side > 0 and i % 4 == 1:
            continue
        k = np.argmax(sc >= smid)
        if k == 0:
            continue
        tp = float(ts[k])
        s.fx(tp - 0.16, A.whoosh(0.34, seed=230 + i, pan_from=0.25 * side, pan_to=0.95 * side), -21)
    t_top = P + 3.25
    s.fx(t_top - 0.02, A.tick(0.07, seed=260), -10)
    s.fx(t_top, A.ping(0.7, f=2637, seed=261), -18)
    s.fx(P + 2.45, A.riser(0.8, seed=262), -20)
    # the audible line: camera speed
    tt = np.arange(0, DUR, 1 / 60)
    pos = np.array([camera(x).pos for x in tt])
    v = np.linalg.norm(np.gradient(pos, axis=0), axis=1) * 60
    vn = np.clip(v / 6000.0, 0, 1) ** 0.7
    pan = np.zeros_like(tt)
    tone = ol.line_tone(DUR, lambda x: float(np.interp(x, tt, vn)), lambda x: float(np.interp(x, tt, pan)), grit=0.25)
    s.fx(0.0, tone, -17)

    def env(x):
        g = np.ones_like(x)
        gap = (x > P - 0.30) & (x < P)
        g[gap] = 0.0
        return g
    return s.write(path, music_env=env)
