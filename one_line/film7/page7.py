"""Stage 7 — the paper world's added layers (S1 THE PAGE, S2/S3 THE FLOOR). Called from paper.py.

S1: the page gets a material (fibre texture), the hero word is set letter by letter out of a slot (staggered
springs: each letter its own stiffness), FIG. 1 is mounted (lift shadow), a loupe tracks the contact patch and
magnifies it (x2.1, footage + line + bike matte re-composited inside the lens), and four frame-by-frame insets are
pulled out of the photograph on the beats by elbow leader lines: one tracked source frame each.
S2/S3: figures stand on springs (distinct per figure), carry a paper mount, and raise sky callouts on hairlines;
dashed echo rules shadow the red line on the floor."""
import math, functools
import v7
import numpy as np, skia
import ol, wl
from ol import PAPER, INK, RED, BEAT, ARCHIVO, PlanePath, PlaneImage, fill, stroke, path_poly, seg, ease_io, ease_expo_out
from wl import PAGE, mono_on
import exp_a
from exp_a import PH, SA, SZ, ONE_SIZE, ONE_X, ONE_BASE, LW, t_src
from tl import b, DROP
from comp7 import PaperFloor, spring, back_out, trim

GROUND = (-7000.0, -42000.0, 15000.0, 47000.0)


def ground(order=1e7):
    return PaperFloor(PAGE, GROUND, tile_units=900.0)


class FloorPath(PlanePath):
    """A path lying on the floor, sorted right after the ground (under everything standing)."""

    _drawing = False

    def depth(self, cam):                        # sorted as ground; fogged by where it really is
        return PlanePath.depth(self, cam) if self._drawing else 5e8

    def draw(self, r):
        self._drawing = True
        try:
            PlanePath.draw(self, r)
        finally:
            self._drawing = False


def floorize(items):
    """Floor-lying paths (the grid) sorted as ground: in Stage 5 the grid's sort anchor fell behind the camera in
    S2/S3 and the rules were painted over the standing cards."""
    for it in items:
        if isinstance(it, PlanePath) and not isinstance(it, FloorPath):
            it.__class__ = FloorPath
    return items


# ------------------------------------------------------------------ ONE, letter by letter out of a slot
ONE_OUT = 4.98                     # It2C: just after the drop; the hang opens on a clear page
ONE_SPRINGS = [(1.55, 0.50, 0.06), (1.85, 0.44, 0.15), (2.2, 0.40, 0.23)]    # freq, zeta, delay: O heavy, E light


@functools.lru_cache(maxsize=1)
def one_glyphs():
    gl, w = ol.glyph_paths("ONE", ARCHIVO, ONE_SIZE, 900, 62)
    cap = ol.text_path("ONE", ARCHIVO, ONE_SIZE, 900, 62)[2]
    return gl, w, cap


def one_items(t):
    gl, w, cap = one_glyphs()
    items = []
    slot = skia.Path(); slot.addRect(skia.Rect.MakeLTRB(ONE_X - 80, ONE_BASE - cap * 1.6, ONE_X + w + 80, ONE_BASE + 1.0))
    for i, (ch, p, x, a) in enumerate(gl):
        fr, z, dl = ONE_SPRINGS[i]
        u = spring(t, 0.0, fr, z, dl)
        dy = (1 - u) * cap * 1.12
        if v7.V.get("fold", "2C") == "2C":      # It2C: after the drop ONE goes back into its slot, E first
            j = 2 - i
            dy += cap * 1.15 * seg(t, ONE_OUT + 0.07 * j, ONE_OUT + 0.36 + 0.07 * j, ol.ease_expo_in)
        q = skia.Path(); q.addPath(p, ONE_X, ONE_BASE + dy)
        q = skia.Op(q, slot, skia.PathOp.kIntersect_PathOp) or skia.Path()
        a_ = min(1.0, max(0.0, u) / 0.45) ** 1.5       # It2 fix: a sliver at the slot is faint, not an underscore
        items.append(PlanePath(PAGE, q, fill(INK, a_), order=-5))
    # the slot rule: drawn across first, then it thins into the baseline
    k = ease_expo_out(seg(t, 0.0, 0.35, lambda v: v))
    if k > 0:
        r = skia.Path(); r.moveTo(72, ONE_BASE + 10); r.lineTo(72 + 936 * k, ONE_BASE + 10)
        items.append(PlanePath(PAGE, r, stroke(INK, 2.0, 0.85 - 0.55 * seg(t, 0.6, 1.4)), order=-4.5))
        items.append(mono_on(PAGE, "BASELINE  930", 1008, ONE_BASE + 22, 15, INK, 0.5 * (1 - seg(t, 2.0, 2.6)),
                             anchor=(1, 0), chars=(t - 0.25) * 60, order=-4.5))
    return items


# ------------------------------------------------------------------ FIG. 1: mount + lift shadow
def mount_items(t):
    x, y, w, h = PH
    sh = skia.Path(); sh.addRect(skia.Rect.MakeXYWH(x + 10, y + 16, w, h))
    return [PlanePath(PAGE, sh, fill(INK, 0.22, blur=18.0), order=330),
            PlanePath(PAGE, path_poly(ol.rect_poly(x, y, w, h)), stroke(INK, 1.2, 0.35), order=290)]


# ------------------------------------------------------------------ the loupe
LOUPE_R, LOUPE_K = 118.0, 2.1
T_LOUPE = (b(1) + 0.02, b(6) + 0.30)


def _line_page_pts(lp, s0, s1):
    pts = lp.part(s0, s1)
    return np.stack([pts[:, 0], -pts[:, 2]], 1) if len(pts) else np.zeros((0, 2))


def loupe_items(t, lp, head_s, head_page, img, bike):
    if not (T_LOUPE[0] <= t < T_LOUPE[1] + 0.3):
        return []
    app = back_out(seg(t, T_LOUPE[0], T_LOUPE[0] + 0.32, lambda v: v), 1.4)
    out_ = 1 - seg(t, T_LOUPE[1], T_LOUPE[1] + 0.25, ease_expo_out)
    R = LOUPE_R * app * out_
    if R < 2:
        return []
    # follow-through: the lens trails the contact patch (a short moving average of the head)
    c = np.mean([head_page(max(T_LOUPE[0], t - lag)) for lag in (0.0, 0.03, 0.06, 0.09, 0.12)], axis=0)
    c = c + np.array([0.0, -6.0])
    K = LOUPE_K
    circ = skia.Path(); circ.addCircle(float(c[0]), float(c[1]), float(R - 2))
    mrect = (c[0] + (PH[0] - c[0]) * K, c[1] + (PH[1] - c[1]) * K, PH[2] * K, PH[3] * K)
    items = [PlaneImage(PAGE, img, mrect, clip=circ, order=-9.0)]
    sh = head_s(t)
    pp = _line_page_pts(lp, max(0.0, sh - 1400), sh)
    if len(pp) >= 2:
        mp = c[None] + (pp - c[None]) * K
        lpth = path_poly(mp, close=False)
        fp = skia.Path(); stroke(RED, LW * K, cap="round", join="round").getFillPath(lpth, fp)
        fp = skia.Op(fp, circ, skia.PathOp.kIntersect_PathOp) or skia.Path()
        items.append(PlanePath(PAGE, fp, fill(RED), order=-9.2))
        hd = mp[-1]
        dot = skia.Path(); dot.addCircle(float(hd[0]), float(hd[1]), 11.0 * K * 0.6)
        dot = skia.Op(dot, circ, skia.PathOp.kIntersect_PathOp) or skia.Path()
        items.append(PlanePath(PAGE, dot, fill(RED), order=-9.25))
    if bike is not None and t_src(t) < 669.0:
        items.append(PlaneImage(PAGE, bike, mrect, clip=circ, order=-9.3))
    # glass: inner vignette ring + rim + ticks + reading
    rim = skia.Path(); rim.addCircle(float(c[0]), float(c[1]), float(R))
    items.append(PlanePath(PAGE, rim, stroke(INK, 10.0, 0.18), order=-9.35))
    items.append(PlanePath(PAGE, rim, stroke(INK, 2.6, 1.0), order=-9.4))
    tk = skia.Path()
    for ang in (0, 90, 180, 270):
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        tk.moveTo(c[0] + ca * (R + 6), c[1] + sa * (R + 6)); tk.lineTo(c[0] + ca * (R + 24), c[1] + sa * (R + 24))
        tk.moveTo(c[0] + ca * R * 0.16, c[1] + sa * R * 0.16); tk.lineTo(c[0] + ca * R * 0.34, c[1] + sa * R * 0.34)
    items.append(PlanePath(PAGE, tk, stroke(INK, 1.8, 0.9), order=-9.4))
    tt = t - T_LOUPE[0] - 0.2
    items.append(mono_on(PAGE, f"x{K:.1f}  CONTACT PATCH", c[0] + R * 0.72 + 14, c[1] - R * 0.72 - 26, 17, INK, 0.95,
                         chars=tt * 50, order=-9.4))
    items.append(mono_on(PAGE, f"SRC {ol.tc(t_src(t))}", c[0] + R * 0.72 + 14, c[1] - R * 0.72 - 2, 17, INK, 0.6,
                         chars=tt * 50 - 6, order=-9.4))
    lead = skia.Path(); lead.moveTo(c[0] + R * 0.707, c[1] - R * 0.707); lead.lineTo(c[0] + R * 0.72 + 8, c[1] - R * 0.72 - 8)
    items.append(PlanePath(PAGE, lead, stroke(INK, 1.4, 0.8), order=-9.4))
    return items


# ------------------------------------------------------------------ frame-by-frame insets
INSET_Y, INSET_W, INSET_H, INSET_GAP = 1664.0, 204.0, 112.0, 40.0
INSET_SRC_W = 84.0                       # source pixels across an inset (about x3.4 of the page photo)


def inset_x(i):
    return 72.0 + i * (INSET_W + INSET_GAP)


@functools.lru_cache(maxsize=8)
def _inset_frame(st):
    return ol.grade_red(ol.frame(SA, SZ, st), keep=0.25)


def inset_items(t, lp, head_s):
    items = []
    if t >= DROP + 1.6:
        return items
    for i, k in enumerate((2, 3, 4, 5)):
        tb = b(k)
        if t < tb:
            continue
        sb = head_s(tb)
        p = lp.at(sb); p2 = np.array([p[0], -p[2]])
        st = t_src(tb)
        x0 = inset_x(i)
        # elbow leader: down from the tick to under the photo, across, down into the inset
        yb = PH[1] + PH[3] + 13
        ld = skia.Path(); ld.moveTo(p2[0], p2[1] + 30); ld.lineTo(p2[0], yb); ld.lineTo(x0 + INSET_W / 2, yb)
        ld.lineTo(x0 + INSET_W / 2, INSET_Y - 4)
        u = seg(t, tb + 0.03, tb + 0.30, ease_io)
        if u > 0:
            items.append(PlanePath(PAGE, trim(ld, 0, u), stroke(INK, 1.5, 0.85, join="miter"), order=-8.5,
                                   bounds=(-400, 0, 1900, 2000)))
            d0 = skia.Path(); d0.addCircle(float(p2[0]), float(yb), 4.0 * min(1, u * 4))
            items.append(PlanePath(PAGE, d0, fill(INK), order=-8.6))
        # the inset opens downward on a spring (its own stiffness per beat)
        o = spring(t, tb + 0.24, 2.6 - 0.25 * i, 0.55)
        if o <= 0.001:
            continue
        hh = INSET_H * max(0.0, o)
        clip = skia.Path(); clip.addRect(skia.Rect.MakeXYWH(x0, INSET_Y, INSET_W, min(hh, INSET_H * 1.06)))
        sx = (p2[0] - PH[0]) * 640 / PH[2]; sy = (p2[1] - PH[1]) * 268 / PH[3]
        sc = INSET_W / INSET_SRC_W
        rect = (x0 + INSET_W / 2 - sx * sc, INSET_Y + INSET_H / 2 - sy * sc, 640 * sc, 268 * sc)
        items.append(PlaneImage(PAGE, _inset_frame(round(st, 3)), rect, clip=clip, order=-8.7, cubic=True))
        box = skia.Path(); box.addRect(skia.Rect.MakeXYWH(x0, INSET_Y, INSET_W, min(hh, INSET_H)))
        items.append(PlanePath(PAGE, box, stroke(INK, 1.6, 0.9), order=-8.8))
        if o > 0.6:
            cx_, cy_ = x0 + INSET_W / 2, INSET_Y + INSET_H / 2
            ch = skia.Path()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ch.moveTo(cx_ + dx * 12, cy_ + dy * 12); ch.lineTo(cx_ + dx * 30, cy_ + dy * 30)
            items.append(PlanePath(PAGE, ch, stroke(PAPER, 1.6, 0.9), order=-8.9))
            dt = skia.Path(); dt.addCircle(cx_, cy_, 5.5)
            items.append(PlanePath(PAGE, dt, fill(RED), order=-8.9))
        items.append(mono_on(PAGE, f"F.{i + 1:02d}  {ol.tc(st)}", x0, INSET_Y + INSET_H + 14, 15, INK, 0.85,
                             chars=(t - tb - 0.4) * 50, order=-8.8))
    return items


CAPTION_Y = INSET_Y + INSET_H + 52        # FIG. 1's caption moves under the inset row


# ------------------------------------------------------------------ S2/S3: figures
FIG_SPRINGS = [(1.6, 0.42), (2.1, 0.36), (1.35, 0.5), (1.9, 0.33), (1.7, 0.45), (2.3, 0.38), (1.5, 0.4), (2.0, 0.35)]


def fig_theta(i, t, tu):
    fr, z = FIG_SPRINGS[i % len(FIG_SPRINGS)]
    return 90.0 * spring(t, tu, fr, z)


def mount(plane, rect, order):
    x, y, w, h = rect
    m = 16.0
    p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x - m, y - m, w + 2 * m, h + 2 * m))
    return [PlanePath(plane, p, fill((0.975, 0.972, 0.962)), order=order + 0.4),
            PlanePath(plane, p, stroke(INK, 1.4, 0.25), order=order + 0.3)]


def callout_items(plane, rect, i, t, tu, src):
    """A hairline rising from the card into the sky, carrying the figure's reading."""
    x, y, w, h = rect
    u = seg(t, tu + 0.18, tu + 0.62, ease_expo_out)
    if u <= 0:
        return []
    H = 560.0 + 140.0 * (i % 3)
    top = y - 16 - H * u
    p = skia.Path(); p.moveTo(x + 24, y - 16); p.lineTo(x + 24, top)
    out = [PlanePath(plane, p, stroke(INK, 2.6, 0.85), order=-11.6)]
    tick = skia.Path(); tick.moveTo(x + 24, top); tick.lineTo(x + 24 + 64 * u, top)
    out.append(PlanePath(plane, tick, stroke(INK, 2.6, 0.85), order=-11.6))
    tt = t - tu - 0.45
    for j, (txt, sz, al, dy) in enumerate(((f"FIG. {i + 2}", 58, 1.0, -22), (f"SRC {ol.tc(src)}", 34, 0.75, 52),
                                           ("0.90x", 34, 0.5, 100))):
        it = mono_on(plane, txt, x + 112, top + dy, sz, INK, al, chars=tt * 45 - j * 4, order=-11.7)
        if it is not None:
            out.append(it)
    return out


# ------------------------------------------------------------------ S2/S3: dashed echo rules beside the line
@functools.lru_cache(maxsize=1)
def echo_paths():
    """Page-space offset polylines (+-OFF) of the floor part of the line, and their arc lengths."""
    import paper
    g = paper.geometry()
    lp = g["lp"]
    s0, s1 = g["s_K"], g["s_V"] - 2600
    ss = np.arange(s0, s1, 40.0)
    P = np.array([lp.at(s) for s in ss])
    keep = np.abs(P[:, 1]) < 1.0
    ss, P = ss[keep], P[keep]
    pg = np.stack([P[:, 0], -P[:, 2]], 1)
    tg = np.gradient(pg, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True) + 1e-9
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    return ss, pg, nr


def echo_items(t, head_s, cam_z=None):
    """Iteration 2 fix: the rules exist only ahead of the camera and fade in with distance (v1 of this drew them
    through the near clip, where a rule began abruptly mid-frame)."""
    ss, pg, nr = echo_paths()
    sh = head_s(t - 0.22)
    z = -pg[:, 1]
    m = ss < sh
    if cam_z is not None:
        m &= z > cam_z + 350.0
    if m.sum() < 3:
        return []
    idx = np.nonzero(m)[0]
    items = []
    for off, al in ((96.0, 0.55), (-96.0, 0.55), (180.0, 0.25)):
        for a in range(0, len(idx) - 1, 6):
            j = idx[a:a + 7]
            if len(j) < 2 or np.any(np.diff(j) != 1):
                continue
            q = pg[j] + nr[j] * off
            fade = 1.0 if cam_z is None else seg(float(z[j].mean()), cam_z + 350.0, cam_z + 2400.0)
            if fade <= 0.01:
                continue
            pt = stroke(INK, 2.0, al * fade)
            pt.setPathEffect(skia.DashPathEffect.Make([26.0, 18.0], float((ss[j[0]] - ss[0]) % 44.0)))
            items.append(FloorPath(PAGE, path_poly(q, close=False), pt, order=0))
    return items
