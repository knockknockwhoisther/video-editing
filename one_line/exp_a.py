"""EXPERIMENT A — THE CONTINUOUS LINE.
A Swiss editorial page (seen straight down, long lens). The rider draws the line: the red line is the real
racing line of the bike, the rear-tyre contact patch tracked frame by frame in the static-camera shot
(11:05.3 - 11:08.9). The line leaves the bike, turns 90 degrees, threads the counter of the O and runs up the
page. On the drop the camera tilts from top-down to a low chase: the page becomes the floor of a 3D world
and the line becomes the camera's path into depth."""
import os, json, math, functools
import numpy as np, skia
import cx, ol, wl
from ol import (PAPER, INK, RED, RULE, GREY, BEAT, SONG_DROP, ARCHIVO, PLEX, PlanePath, PlaneImage, LinePath,
                line_items, fill, stroke, path_poly, seg, keys, ease_io, ease_expo_out, ease_expo_in, clamp01, render)
from wl import PAGE, page_pt, orbit, set_type, mono_on

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(HERE, "graphics")
NAME = "A_continuous_line"
DUR = 6.0
S0 = SONG_DROP - 8 * BEAT          # song 6.862: the drop lands at local 4.884
GRAIN = 0.018


def b(k):
    return k * BEAT


DROP = b(8)
SA, SZ = 664.8, 672.0
PH = (-220.0, 1000.0, 1520.0, 1520.0 / 640 * 268)       # the photo on the page
LW = 10.0                                                # line width (page units)


def src2page(sx, sy):
    return np.array([PH[0] + sx * PH[2] / 640, PH[1] + sy * PH[3] / 268])


def t_src(t):
    return 665.30 + max(0.0, t - b(1)) * 1.18


# ------------------------------------------------------------------ the tracked racing line
@functools.lru_cache(maxsize=1)
def contact():
    back = json.load(open(os.path.join(G, "trk666_tyre_back.json")))
    fwd = json.load(open(os.path.join(G, "trk666_tyre.json")))
    rows = sorted([r for r in back if r[0] < 665.999] + fwd, key=lambda r: r[0])
    rows = [r for r in rows if 665.28 <= r[0] <= 668.95]
    ts = np.array([r[0] for r in rows])
    xy = np.array([[r[1], r[2] + r[4] / 2 - 5] for r in rows])
    k = 7
    pad = np.pad(xy, ((k // 2, k // 2), (0, 0)), mode="edge")
    sm = np.stack([np.convolve(pad[:, i], np.ones(k) / k, "valid") for i in (0, 1)], 1)
    pg = np.array([src2page(*p) for p in sm])
    return ts, pg


# where the line turns: the counter of the O in ONE
ONE_SIZE, ONE_X, ONE_BASE = 640.0, 58.0, 930.0


@functools.lru_cache(maxsize=1)
def o_counter_x():
    gl, _ = ol.glyph_paths("ONE", ARCHIVO, ONE_SIZE, 900, 62)
    b_ = gl[0][1].computeTightBounds()
    return ONE_X + b_.centerX()


@functools.lru_cache(maxsize=1)
def geometry():
    ts, pg = contact()
    LX = o_counter_x()
    c_end = pg[-1]
    K = np.array([LX, c_end[1]])
    pts = [np.array([x, y, 0.0]) for x, y in pg]
    pts.append(np.array([K[0], K[1], 0.0]))
    north = [(LX, 480, 0), (LX, -1400, 0), (LX, -2600, 0)]
    lift = ol.catmull(np.array([(LX, -2600, 0), (LX, -3800, 0), (LX + 40, -5200, 80), (LX + 220, -7600, 230),
                                (LX + 420, -10500, 330), (LX + 300, -15000, 360), (LX + 200, -24000, 380)]), 20)
    pts += [np.array(p, float) for p in north] + [np.array(p) for p in lift[1:]]
    page3 = np.array(pts)
    world = np.stack([page3[:, 0], -page3[:, 2], -page3[:, 1]], 1)
    lp = LinePath(world, step=3.0)
    # arc length of each contact sample (prefix of the path)
    d = np.linalg.norm(np.diff(pg, axis=0), axis=1)
    s_bike = np.concatenate([[0], np.cumsum(d)])
    s_K = s_bike[-1] + abs(c_end[0] - LX)
    return lp, ts, s_bike, s_K, K, LX


def s_at_y(y):
    lp, ts, s_bike, s_K, K, LX = geometry()
    return s_K + (K[1] - y)


def head_s(t):
    lp, ts, s_bike, s_K, K, LX = geometry()
    if t < b(1):
        return 0.0
    if t < b(6):
        return float(np.interp(t_src(t), ts, s_bike))
    if t < b(7):
        return s_bike[-1] + (s_at_y(480) - s_bike[-1]) * ease_io((t - b(6)) / BEAT)
    if t < DROP:
        u = (t - b(7)) / (DROP - b(7))
        return s_at_y(480) + (s_at_y(-1100) - s_at_y(480)) * (u ** 2)
    u = t - DROP
    return s_at_y(-1100) + 2600.0 * u + 0.5 * 2600.0 * u * u


def head_page(t):
    lp = geometry()[0]
    p = lp.at(head_s(t))
    return np.array([p[0], -p[2]])


# ------------------------------------------------------------------ camera
def smin(a, b_, k=160.0):
    h = clamp01(0.5 + 0.5 * (b_ - a) / k)
    return b_ * (1 - h) + a * h - k * h * (1 - h)


def camera(t):
    lp, ts, s_bike, s_K, K, LX = geometry()
    hp = head_page(t)
    tx = 540 + (450 - 540) * seg(t, b(1), b(6)) + (LX + 230 - 450) * seg(t, b(6), DROP)
    ty = smin(1000.0 - 6 * t, hp[1] + 420.0)
    top = page_pt(tx, ty)
    # the tilt: top-down (flat, long lens) -> low chase (wide lens). It starts a frame before the drop.
    k = seg(t, DROP - 0.04, DROP + 0.80, ease_io)           # the controlled tilt
    k2 = seg(t, DROP + 0.55, DUR + 0.2, ease_io)            # then it settles into a low chase
    pitch = 90 - (90 - 30) * k - (30 - 13) * k2
    dist = 2400 - (2400 - 1750) * k - (1750 - 1150) * k2
    f0 = 2400 + 260 * seg(t, b(1), b(6)) - 260 * seg(t, b(6), DROP)
    f = f0 - (f0 - 1250) * k - (1250 - 1000) * k2
    chase = lp.at(head_s(t) - 1150) + np.array([70, -60, 0])
    target = top * (1 - k) + chase * k
    roll = -2.5 * math.sin(math.pi * k)
    return orbit(target, 0.0, pitch, dist, f, roll)


# ------------------------------------------------------------------ scene
# photographs printed further up the page; on the drop they hinge up and stand (a, z, src, x, bottom y, width)
NORTH = [(279.2, 281.6, 280.30, 330, -1650, 1000),
         (617.6, 622.0, 619.40, -855, -2900, 1000),
         (719.0, 724.4, 720.70, 335, -4300, 1040),
         (279.2, 281.6, 281.00, -815, -5800, 1040),
         (617.6, 622.0, 620.40, 530, -7400, 1100)]


def t_up(i):
    return DROP + 0.15 + i * BEAT / 4          # the panels stand up in a cascade, on sixteenths

@functools.lru_cache(maxsize=4)
def far_panels():
    shots = [(279.2, 281.6, 280.3, -520, 6200, 14), (617.6, 622.0, 619.6, 980, 8200, -22), (719.0, 724.4, 720.9, -180, 11000, 8)]
    return shots


def frame(t, ctx=None):
    if t > DROP - 0.04:      # the tilt and the chase: sub-frame motion blur
        n = 9 if t < DROP + 1.0 else 5
        return ol.mblur(lambda x: _frame(x), t, n=n, shutter=0.5 / 30)
    return _frame(t)


@functools.lru_cache(maxsize=4)
def plate(width=640):
    """Clean plate of the static S1 shot.  640: the original.  1920: rebuilt from the 1080p media by a per-pixel
    median over 665.1-672.1 s (logical), see stage7/iteration_03/phase2_footage/README.md."""
    import cv2
    name = "plate_666.png" if width == 640 else f"plate_666_{width}x{int(round(width * 268 / 640))}.png"
    return cv2.cvtColor(cv2.imread(os.path.join(G, name)), cv2.COLOR_BGR2RGB)


@functools.lru_cache(maxsize=1)
def tyre_track():
    back = json.load(open(os.path.join(G, "trk666_tyre_back.json")))
    fwd = json.load(open(os.path.join(G, "trk666_tyre.json")))
    rows = sorted([r for r in back if r[0] < 665.999] + fwd, key=lambda r: r[0])
    return rows


def bike_rgba(st, graded):
    """The bike, cut out against the clean plate, so the line can be painted UNDER it (on the asphalt)."""
    import cv2
    f = ol.frame(SA, SZ, st).astype(np.int16)
    k = f.shape[1] / 640.0                       # media scale: tracking data and kernels are in logical 640 px
    kb = int(round(5 * k)) | 1
    d = np.abs(cv2.GaussianBlur(f, (kb, kb), 0) - cv2.GaussianBlur(plate(f.shape[1]).astype(np.int16), (kb, kb), 0)).max(2)
    m = (d > 26).astype(np.uint8)
    x, y, w, h = (v * k for v in cx.interp_track(tyre_track(), st))
    box = np.zeros_like(m)
    x0, x1 = int(x - w * 0.9), int(x + w * 2.4)
    y0, y1 = int(y - h * 1.9), int(y + h * 0.62)
    box[max(0, y0):y1, max(0, x0):x1] = 1
    m = m * box
    ko, kc = int(round(3 * k)), int(round(9 * k))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((ko, ko), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((kc, kc), np.uint8))
    if k > 1.0:                                  # high-res media: fill interior holes (bike pixels close to the plate)
        inv = (1 - m).astype(np.uint8); ff = inv.copy()
        cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 0)
        m = np.maximum(m, ff)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.9 * k)
    rgba = np.dstack([graded, (np.clip(a, 0, 1) * 255).astype(np.uint8)])
    return rgba


def _frame(t, ctx=None):
    lp, ts, s_bike, s_K, K, LX = geometry()
    cam = camera(t)
    items = []
    # grid: the page's 12-column system, extended to infinity
    items += wl.grid_items(alpha=0.9 * seg(t, 0.0, 0.45), width=1.8)
    # photo (live footage, editorial grade: monochrome except the reds)
    st = t_src(t)
    img = ol.grade_red(ol.frame(SA, SZ, st))
    items.append(PlaneImage(PAGE, img, PH, order=300))
    if t >= b(1) and st < 669.0:
        items.append(PlaneImage(PAGE, bike_rgba(st, img), PH, order=-2.5))
    items.append(wl.crop_marks(PAGE, PH, INK, 0.9, order=-3))
    # ONE — animated tracking: opens wide and closes on the first beat
    tr = 0.10 * (1 - ease_expo_out(t / 0.9))
    it, box = set_type(PAGE, "ONE", ONE_X, ONE_BASE, ONE_SIZE, INK, 900, 62, tracking=tr)
    items.append(it)
    # LINE further up the page, set against the line
    hp_line = wl.hinge_plane(-330, 90 * seg(t, DROP, DROP + 0.42, ease_io))
    it2, box2 = set_type(hp_line, "LINE", LX + 70, -330, ONE_SIZE, INK, 900, 62, order=-12)
    items.append(it2)
    items.append(PlanePath(hp_line, path_poly(ol.rect_poly(box2[0] + box2[2] + 40, -330 - 92, 92, 92)), fill(RED), order=-12))
    for i, (a, z, st0, x, yb, w) in enumerate(NORTH):
        th = 90 * seg(t, t_up(i), t_up(i) + 0.4, ease_expo_out)
        hp = wl.hinge_plane(yb, th)
        h = w / 640 * 268
        fr = ol.grade_red(ol.frame(a, z, st0 + max(0.0, t - DROP) * 0.9))
        items.append(PlaneImage(hp, fr, (x, yb - h, w, h), order=-11))
        items.append(wl.crop_marks(hp, (x, yb - h, w, h), INK, 0.9, order=-11.5))
        items.append(mono_on(hp, f"FIG. {i + 2}  SRC {ol.tc(st0)}", x, yb + 28, 19, INK, 0.9, order=-11.5))
        if th > 1:
            items.append(wl.shadow_item(wl.standing_plane(x, -yb, h * math.sin(math.radians(th))), w,
                                        h * math.sin(math.radians(th)), alpha=0.06 * th / 90))
    # editorial furniture
    for txt, x, y, al, a0 in [("ONE LINE", 72, 72, 1.0, 0.0), ("A STUDY OF ONE TRAJECTORY", 72, 106, 0.55, 0.15)]:
        items.append(mono_on(PAGE, txt, x, y, 24, INK, al, chars=(t - a0) * 40))
    items.append(mono_on(PAGE, "A / EDITORIAL", 1008, 72, 24, INK, 1.0, anchor=(1, 0), chars=(t - 0.1) * 40))
    items.append(mono_on(PAGE, "FIG. 1  REAR TYRE CONTACT PATCH, TRACKED FRAME BY FRAME", 72, PH[1] + PH[3] + 40, 20, INK,
                         0.9, chars=(t - 0.3) * 70))
    items.append(mono_on(PAGE, f"SRC {ol.tc(665.30)} — {ol.tc(668.90)}   24 FPS   1.18x", 72, PH[1] + PH[3] + 70, 20, INK,
                         0.55, chars=(t - 0.45) * 70))
    # the line
    sh = head_s(t)
    if t >= b(1):
        items += line_items(lp, 0.0, sh, LW, RED, normals=(0, -1, 0), chunk=220.0, order=-2)
        if t < DROP + 0.1:
            hp = head_page(t)
            r_ = 11 * ease_expo_out((t - b(1)) / 0.15)
            dot = skia.Path(); dot.addCircle(float(hp[0]), float(hp[1]), float(r_))
            items.append(PlanePath(PAGE, dot, fill(RED), order=-4))
    # beat measurements along the racing line: tick + source timecode
    for k in (2, 3, 4, 5):
        tb = b(k)
        if t >= tb:
            sb = head_s(tb)
            p = lp.at(sb); tg = lp.tangent(sb)
            p2 = np.array([p[0], -p[2]]); t2 = np.array([tg[0], -tg[2]]); t2 /= np.linalg.norm(t2) + 1e-9
            grow = ease_expo_out((t - tb) / 0.18)
            items.append(wl.tick_items(PAGE, p2, t2, length=46 * grow, width=2.6, col=INK, order=-8))
            nrm = np.array([-t2[1], t2[0]])
            if nrm[1] < 0:
                nrm = -nrm
            lab = p2 + nrm * 44
            items.append(mono_on(PAGE, ol.tc(t_src(tb)), lab[0], lab[1], 19, INK, 0.95, anchor=(0.5, 0),
                                 chars=(t - tb) * 60, order=-8))
    # the corner: a precise 90 degree turn, measured
    if t >= b(6) + 0.2:
        a_ = ease_expo_out((t - b(6) - 0.2) / 0.2)
        sq = skia.Path(); sq.addRect(skia.Rect.MakeXYWH(float(K[0] + 6), float(K[1] - 40), 34 * a_, 34 * a_))
        items.append(PlanePath(PAGE, sq, stroke(INK, 2.2), order=-8))
        items.append(mono_on(PAGE, "90°", K[0] + 52, K[1] - 34, 20, INK, 1.0, chars=(t - b(6) - 0.2) * 30, order=-8))
    return render(cam, items, PAPER, fog=(PAPER, 9000.0, 2600.0))


# ------------------------------------------------------------------ sound
def sound(path):
    s = cx.Sound(DUR, S0)
    A = cx.A
    for i in range(13):
        s.fx(0.05 + i * 0.03, A.tick(0.03, seed=100 + i), -24)
    s.fx(b(1), A.tick(0.08, seed=120), -10)
    s.fx(b(1), A.ping(0.5, f=1760, seed=121), -22)
    s.eng(b(1), 665.30, b(6) - b(1) + 0.6, -12, speed=1.18)
    for k in (2, 3, 4, 5):
        s.fx(b(k), A.tick(0.06, seed=130 + k), -13)
    s.fx(b(6) + 0.2, A.tick(0.07, seed=140), -9)
    s.fx(b(6) + 0.2, A.ping(0.6, f=2637, seed=141), -17)
    s.fx(b(7) - 0.5, A.riser(DROP - b(7) + 0.5, seed=150), -11)
    s.fx(DROP - 0.45, A.reverse_impact(0.45, seed=151), -12)
    s.fx(DROP, A.sub_impact(1.5, seed=152), -4)
    s.fx(DROP - 0.05, A.whoosh(0.7, seed=153, pan_from=0.0, pan_to=0.0), -9)
    for i, n_ in enumerate(NORTH):                 # each standing panel: a mechanical latch + metallic tick
        s.fx(t_up(i) + 0.05, A.tick(0.05, seed=160 + i), -14)
        s.fx(t_up(i) + 0.05, A.ping(0.35, f=1975 + 140 * i, seed=170 + i), -26)

    # the audible line: speed of the head on screen drives a band-passed 'pen' tone
    tt = np.arange(0, DUR, 1 / 120)
    pos = []
    for x in tt:
        cam = camera(x)
        lp = geometry()[0]
        pos.append(cam.proj(lp.at(head_s(x)))[None][0])
    pos = np.array(pos) / cx.S
    v = np.linalg.norm(np.gradient(pos, axis=0), axis=1) * 120
    v = np.where(tt < b(1), 0, v)
    v = np.convolve(v, np.ones(9) / 9, "same")
    vn = np.clip(v / 4000.0, 0, 1) ** 0.6
    pan = np.clip((pos[:, 0] - 540) / 540, -1, 1) * 0.6
    tone = ol.line_tone(DUR, lambda x: float(np.interp(x, tt, vn)), lambda x: float(np.interp(x, tt, pan)), grit=0.7)
    s.fx(0.0, tone, -15)
    return s.write(path)
