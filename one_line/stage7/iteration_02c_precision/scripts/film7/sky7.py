"""Stage 7 / Iteration 2 — S2/S3: the paper world becomes a place, lit by one low sun.

Treatments (v7 "sky"):
  A  TYPE MONUMENTS: SPEED and PRECISION stand on the paper horizon as ink monoliths flanking the portal; a low sun
     behind them throws their letter-shadows (and every card's) the length of the floor toward the camera; the far
     layer is rendered as its own pass with aerial perspective and depth blur.
  B  HALFTONE HORIZON: one giant halftone print of a racing frame (ink dots on paper, playing slowly) closes the
     world as a backdrop wall; far-layer depth blur; v1 shadows.
  C  A + B combined: the monuments are printed — their faces carry halftone footage — under the long sun.
  D  THE FOLD (round 2): no objects on the horizon. The far end of the page itself hinges up on a spring (the film's
     hinge grammar at world scale) and becomes the sky: a vertical sheet carrying the drafting grid and one word
     printed huge, lifted off the floor as it rises. The sun moves behind the camera, so every card's shadow runs
     away from us toward the fold, converging with the grid.
  E  D without the printed word (grid only).
  0  Iteration 1 behaviour.
Compositing: floor pass (ground, grid, rules, shadows) -> far pass (blurred, own fog) -> standing pass over it."""
import math, functools
import numpy as np, skia, cv2
import cx, ol, wl
from ol import PAPER, INK, ARCHIVO, PlanePath, PlaneImage, Extruded, Plane, fill, path_poly, seg, ease_io, render
from comp7 import render_rgba, render_over, PaperFloor
from page7 import FloorPath
from comp7 import spring
import v7
import cine7

SUN = np.array([-0.62, 0.36, -0.70]); SUN = SUN / np.linalg.norm(SUN)   # a low sun ahead-right: shadows rake left, toward us
SUN_D = np.array([0.42, 0.30, 0.86]); SUN_D = SUN_D / np.linalg.norm(SUN_D)  # D/E: low sun behind-left: shadows run ahead
FAR_FOG = (PAPER, 45000.0, 8000.0)


def active():
    return v7.on("sky", "A", "B", "C", "D", "E", "F")


def long_shadows():
    return v7.on("sky", "A", "C", "D", "E", "F")


def fold():
    return v7.on("sky", "D", "E", "F")


def sun():
    return SUN_D if fold() else SUN


# ------------------------------------------------------------------ projected shadows (any plane -> the floor)
def shadow_matrix(plane, L=None):
    """Affine map: plane coords (x, y) -> page coords of the point's shadow on the floor y = 0 (parallel light L)."""
    L = sun() if L is None else L

    def S(x, y):
        P = plane.point(x, y)
        Q = P - L * (P[1] / L[1])
        return np.array([Q[0], -Q[2]])
    o, a, b = S(0, 0), S(1, 0), S(0, 1)
    ax, by = a - o, b - o
    m = skia.Matrix()
    m.setAll(float(ax[0]), float(by[0]), float(o[0]), float(ax[1]), float(by[1]), float(o[1]), 0.0, 0.0, 1.0)
    return m


class ShadowPath(FloorPath):
    """Shadows sort after the ground and the floor rules (they darken the drafting) but under everything standing."""

    def depth(self, cam):
        return PlanePath.depth(self, cam) if self._drawing else 4e8


def cast(plane, path, alpha=0.13, blur=5.0):
    p = skia.Path()
    m = shadow_matrix(plane)
    path.transform(m, p)
    if p.isEmpty():
        return None
    if fold():                 # It2B: a long shadow fades and softens along its length (no flat grey wedges)
        b = path.computeTightBounds()
        base = m.mapXY(b.centerX(), b.bottom()); tip = m.mapXY(b.centerX(), b.top())
        paint = skia.Paint(AntiAlias=True)
        paint.setShader(skia.GradientShader.MakeLinear(
            [skia.Point(base.x(), base.y()), skia.Point(tip.x(), tip.y())],
            [skia.Color4f(*map(float, INK), float(alpha)).toColor(), skia.Color4f(*map(float, INK), 0.0).toColor()]))
        paint.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(blur * 2.4)))
        return ShadowPath(wl.PAGE, p, paint, order=0)
    return ShadowPath(wl.PAGE, p, fill(INK, alpha, blur=blur), order=0)


def rect_path(x, y, w, h):
    p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x, y, w, h))
    return p


# ------------------------------------------------------------------ halftone (the paper world's way of showing footage)
@functools.lru_cache(maxsize=24)
def halftone(a, z, st, w=1600, cell=11, ink=None, paper=None):
    fr = ol.frame(a, z, st)
    g = cv2.cvtColor((np.clip(fr, 0, 1) * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    g = np.clip((g - 0.06) / 0.88, 0, 1) ** 1.15
    h = int(round(w * fr.shape[0] / fr.shape[1]))
    nx, ny = w // cell, h // cell
    cells = cv2.resize(g, (nx, ny), interpolation=cv2.INTER_AREA)
    r = cell * 0.5 * np.sqrt(np.clip(1 - cells, 0, 1)) * 1.22                 # dot radius from darkness
    yy, xx = np.mgrid[0:ny * cell, 0:nx * cell].astype(np.float32)
    ci, cj = (yy // cell).astype(int), (xx // cell).astype(int)
    d = np.hypot(xx - (cj + 0.5) * cell, yy - (ci + 0.5) * cell)
    m = np.clip(r[ci, cj] - d + 0.5, 0, 1)[..., None]
    ink = np.asarray(INK if ink is None else ink, np.float32); pap = np.asarray(PAPER if paper is None else paper, np.float32)
    return (pap * (1 - m) + ink * m).astype(np.float32)


# ------------------------------------------------------------------ the far layer
MONUMENTS = [  # word, left x, z of the face, cap height, yaw
    ("SPEED", 3000.0, 22000.0, 5200.0, -10.0),
    ("PRECISION", -3200.0, 27000.0, 4300.0, 10.0),
]
HT_CLIP = (43.6, 48.4, 45.2)


@functools.lru_cache(maxsize=4)
def word(word_, cap):
    path, w, c, _ = ol.text_path(word_, ARCHIVO, 100.0, 900, 62)
    k = cap / c
    m = skia.Matrix.Scale(k, k); m.postTranslate(0, cap)          # baseline at plane y = cap (the floor)
    p = skia.Path(); path.transform(m, p)
    return p, w * k


def monument_plane(x_right_or_left, z, cap, yaw, w):
    a = math.radians(yaw)
    ex = np.array([math.cos(a), 0.0, -math.sin(a)])
    return Plane(np.array([x_right_or_left, -cap, z]), ex, (0, 1, 0))


def far_items(t):
    """Items of the far layer (their own pass) and their floor shadows (floor pass)."""
    far, floor = [], []
    if v7.on("sky", "A", "C"):
        st = HT_CLIP[2] + max(0.0, t - 5.0) * 0.45
        for i, (wd, x, z, cap, yaw) in enumerate(MONUMENTS):
            p, w = word(wd, cap)
            x0 = x if x > 0 else x - w * math.cos(math.radians(yaw))
            pl = monument_plane(x0, z, cap, yaw, w)
            rise = seg(t, 5.0 + 0.35 * i, 6.2 + 0.35 * i, ease_io)        # they surface out of the horizon haze
            if v7.on("sky", "C"):
                img = halftone(HT_CLIP[0], HT_CLIP[1], round(st + 1.3 * i, 2))
                face = {"img": img, "rect": wl.cover_rect(img.shape[1], img.shape[0], w, cap)}
            else:
                face = INK * 1.0
            far.append(Extruded(pl, p, 420.0, face, np.array([0.30, 0.295, 0.285]), order=0, fog=True,
                                edge=(INK, 6.0) if v7.on("sky", "C") else None))
            if long_shadows():
                s = cast(pl, p, alpha=0.20 * rise, blur=10.0)
                if s is not None:
                    floor.append(s)
    if fold():
        far += fold_items(t)
    if v7.on("sky", "B"):
        W, H, Z = 42000.0, 42000.0 * 268 / 640, 30000.0
        pl = Plane(np.array([-W / 2 + 300, -H, Z]), (1, 0, 0), (0, 1, 0))
        st = HT_CLIP[2] + max(0.0, t - 5.0) * 0.45
        img = halftone(HT_CLIP[0], HT_CLIP[1], round(st, 2), w=2400, cell=13)
        far.append(PlaneImage(pl, img, (0, 0, W, H), order=0))
    return far, floor


# ------------------------------------------------------------------ D/E: the fold
FOLD_Y = -24000.0          # page y of the crease (world z 24000): far enough that the word stays whole in a 9:16 frame
FOLD_H = 40000.0           # how much page folds up
FOLD_FOG = (PAPER, 26000.0, 5000.0)


def fold_fog(t):
    """It2B: the haze lifts while the page stands up (it is the event of the shot), returns for the plate."""
    if not cine7.on():
        return FOLD_FOG
    k = seg(t, 5.3, 5.9) * (1 - seg(t, 6.9, 7.6))
    return (PAPER, 26000.0 + 46000.0 * k, 5000.0)
WALL_K = 0.955             # the standing sheet turns a little away from the low sun: a hair darker than the floor
FOLD_WORD = ("SPEED", 320.0, 3400.0)   # word, centre x, cap height


def fold_theta(t):
    import cine7
    if cine7.on():           # It2B: on the beat after the drop, slow and heavy (a large sheet), witnessed by the hang
        return 90.0 * spring(t, 5.4945, 0.50, 0.74)
    return 90.0 * spring(t, 4.95, 0.62, 0.62)


PLAN_FN = [None]          # set by paper.py: (line_x(z), head_z(t)) — the wall's drawing follows the real line
PLATE = (-4300.0, 2300.0, 9400.0, 6200.0)     # plate x0, bottom height above the crease, width, height


def _lift(x, hgt):
    """Sheet coordinates of a point hgt above the crease."""
    return x, FOLD_Y - hgt


def plate_items(pl, t, th):
    """It2B: the SPEED plate becomes an architectural drawing (PL. 02 TRAJECTORY / PLAN). A ruled frame, a modest
    title, and a plan of the very line we are following, inked as the head advances; it arrives after the fold
    has settled (frame 6.95-7.5, title 7.3, plan with the head) instead of standing there as a giant word."""
    out = []
    x0, hb, W, H = PLATE
    xa, ya = _lift(x0, hb + H)
    u = seg(t, 6.95, 7.55, ease_io)
    if u > 0:
        fr = skia.Path(); fr.addRect(skia.Rect.MakeXYWH(xa, ya, W, H))
        from comp7 import trim
        out.append(PlanePath(pl, trim(fr, 0.0, u), ol.stroke(INK, 22.0, 0.55), order=0))
        for (cx_, cy_) in ((xa, ya), (xa + W, ya), (xa, ya + H), (xa + W, ya + H)):   # registration ticks
            tk = skia.Path()
            tk.moveTo(cx_ - 420, cy_); tk.lineTo(cx_ - 140, cy_); tk.moveTo(cx_ + 140, cy_); tk.lineTo(cx_ + 420, cy_)
            tk.moveTo(cx_, cy_ - 420); tk.lineTo(cx_, cy_ - 140); tk.moveTo(cx_, cy_ + 140); tk.lineTo(cx_, cy_ + 420)
            out.append(PlanePath(pl, tk, ol.stroke(INK, 16.0, 0.45 * u), order=0))
    a = seg(t, 7.25, 7.6)
    if a > 0:
        cap = 1150.0
        path, w, c, _ = ol.text_path("SPEED", ARCHIVO, 100.0, 900, 62)
        k = cap / c
        m = skia.Matrix.Scale(k, k); m.postTranslate(xa + 420, ya + 420 + cap)
        wp = skia.Path(); path.transform(m, wp)
        out.append(PlanePath(pl, wp, fill(INK, 0.88 * a), order=0))
        for j, txt in enumerate(("PL. 02", "TRAJECTORY / PLAN", "SCALE 1:2.2")):
            mp_ = ol.text_path(txt, ol.PLEX, 210.0)[0]
            mm = skia.Matrix.Translate(xa + W - 420 - 3600 + 0 * j, ya + 560 + j * 330)
            q = skia.Path(); mp_.transform(mm, q)
            out.append(PlanePath(pl, q, fill(INK, 0.7 * a), order=0))
        rl = skia.Path(); rl.moveTo(xa + 420, ya + 420 + cap + 360); rl.lineTo(xa + W - 420, ya + 420 + cap + 360)
        out.append(PlanePath(pl, rl, ol.stroke(INK, 12.0, 0.5 * a), order=0))
    if PLAN_FN[0] is not None:
        lx, hz = PLAN_FN[0]
        z1 = min(12000.0, hz(t)) if t > 6.95 else 0.0
        if z1 > 200:
            zs = np.linspace(0.0, z1, max(2, int(z1 / 120)))
            xs = np.array([lx(z) for z in zs])
            xm = 300.0
            px = xa + 420 + zs / 12000.0 * (W - 840)
            py = ya + H - 1500 - (xs - xm) * 2.2
            pp = skia.Path(); pp.moveTo(float(px[0]), float(py[0]))
            for X, Y in zip(px[1:], py[1:]):
                pp.lineTo(float(X), float(Y))
            out.append(PlanePath(pl, pp, ol.stroke(INK, 30.0, 0.85, cap="round"), order=0))
            for zt in range(0, int(z1) + 1, 2000):
                X = xa + 420 + zt / 12000.0 * (W - 840)
                tk = skia.Path(); tk.moveTo(X, ya + H - 420); tk.lineTo(X, ya + H - 640)
                out.append(PlanePath(pl, tk, ol.stroke(INK, 12.0, 0.6), order=0))
                lab = ol.text_path(f"{zt // 1000}+{zt % 1000:03d}", ol.PLEX, 170.0)[0]
                q = skia.Path(); lab.transform(skia.Matrix.Translate(X + 60, ya + H - 430), q)
                out.append(PlanePath(pl, q, fill(INK, 0.6), order=0))
    return out


def fold_items(t):
    th = fold_theta(t)
    if th <= 0.2:
        return []
    if v7.on("sky", "F"):
        return fold_items_f(t, th)
    pl = wl.hinge_plane(FOLD_Y, th)
    y0, y1 = FOLD_Y - FOLD_H, FOLD_Y
    out = []
    # draw order on the sheet (engine: larger order = drawn earlier): paper, occlusion, grid, crease, print
    sheet = skia.Path(); sheet.addRect(skia.Rect.MakeLTRB(-60000, y0, 60000, y1))
    out.append(PlanePath(pl, sheet, fill(np.asarray(PAPER) * WALL_K, 1.0), order=4e5, fog=False))
    ao = skia.Path(); ao.addRect(skia.Rect.MakeLTRB(-60000, y1 - 2600, 60000, y1))
    out.append(PlanePath(pl, ao, fill(INK, 0.07 * min(1.0, th / 60.0), blur=900.0), order=3e5, fog=False))
    v, h = wl.grid_paths(-36000, 36000, y0, y1, col=624, col_x0=72 - 624 * 7, rule=624, far_rule=624)
    out.append(PlanePath(pl, v, ol.stroke(ol.RULE, 34.0, 0.75), order=2e5, fog=False))
    out.append(PlanePath(pl, h, ol.stroke(ol.RULE, 34.0, 0.45), order=2e5, fog=False))
    crease = skia.Path(); crease.moveTo(-60000, y1 - 10); crease.lineTo(60000, y1 - 10)
    out.append(PlanePath(pl, crease, ol.stroke(INK, 40.0, 0.22 * min(1.0, th / 30.0)), order=1e5, fog=False))
    if v7.on("sky", "D"):
        wd, cxw, cap = FOLD_WORD
        path, w, c, _ = ol.text_path(wd, ARCHIVO, 100.0, 900, 62)
        k = cap / c
        # the word lies on the far page reading toward us (its foot at the crease) and stands up with the sheet
        m = skia.Matrix.Scale(k, k); m.postTranslate(cxw - w * k / 2, y1 - 3200.0)
        wp = skia.Path(); path.transform(m, wp)
        out.append(PlanePath(pl, wp, fill(INK, 0.92), order=0))
        mono = ol.text_path("PL. 02     TRAJECTORY  /  ELEVATION", ol.PLEX, 380.0)[0]
        mm = skia.Matrix.Translate(cxw - w * k / 2, y1 - 3200.0 - cap - 700.0)
        mp = skia.Path(); mono.transform(mm, mp)
        out.append(PlanePath(pl, mp, fill(INK, 0.7), order=0))
    return out


FOLD_W = 19000.0          # It2B: a finite sheet — its edges show it is a page standing up, not a backdrop


def fold_items_f(t, th):
    pl = wl.hinge_plane(FOLD_Y, th)
    y0, y1 = FOLD_Y - FOLD_H, FOLD_Y
    out = []
    sheet = skia.Path(); sheet.addRect(skia.Rect.MakeLTRB(-FOLD_W, y0, FOLD_W, y1))
    lit = 1.0 + 0.035 * math.sin(math.radians(min(th, 90.0)))        # it turns its face to the sun behind us
    if cine7.on():                                                      # It2B: a standing face, a shade off the ground
        lit = 1.0 - 0.055 * math.sin(math.radians(min(th, 90.0)))
    out.append(PlanePath(pl, sheet, fill(np.clip(np.asarray(PAPER) * lit, 0, 1), 1.0), order=4e5, fog=False))
    ao = skia.Path(); ao.addRect(skia.Rect.MakeLTRB(-FOLD_W, y1 - 2600, FOLD_W, y1))
    out.append(PlanePath(pl, ao, fill(INK, 0.06 * min(1.0, th / 60.0), blur=900.0), order=3e5, fog=False))
    v, h = wl.grid_paths(-FOLD_W, FOLD_W, y0, y1, col=624, col_x0=72 - 624 * 7, rule=624, far_rule=624)
    out.append(PlanePath(pl, v, ol.stroke(ol.RULE, 52.0, 0.8), order=2e5, fog=False))
    out.append(PlanePath(pl, h, ol.stroke(ol.RULE, 52.0, 0.5), order=2e5, fog=False))
    ed = skia.Path()
    ed.moveTo(-FOLD_W, y1); ed.lineTo(-FOLD_W, y0); ed.moveTo(FOLD_W, y1); ed.lineTo(FOLD_W, y0)
    out.append(PlanePath(pl, ed, ol.stroke(INK, 120.0, 0.62 if cine7.on() else 0.42), order=1e5, fog=False))
    crease = skia.Path(); crease.moveTo(-FOLD_W, y1 - 10); crease.lineTo(FOLD_W, y1 - 10)
    out.append(PlanePath(pl, crease, ol.stroke(INK, 40.0, 0.22 * min(1.0, th / 30.0)), order=1e5, fog=False))
    out += plate_items(pl, t, th)
    return out


def figure_shadow(plane, rect):
    return cast(plane, rect_path(*rect), alpha=0.15, blur=5.0)


# ------------------------------------------------------------------ the three-pass composite
def render_paper(cam, items, fog, t):
    if not active():
        return render(cam, items, PAPER, fog=fog)
    far, fl = far_items(t)
    items = items + fl
    floor = [it for it in items if isinstance(it, (FloorPath, PaperFloor))]
    stand = [it for it in items if not isinstance(it, (FloorPath, PaperFloor))]
    base = render(cam, floor, PAPER, fog=fog)
    if far:
        f = render_rgba(cam, far, fold_fog(t) if fold() else FAR_FOG)
        s = cx.S
        sig = 2.6 * s                                     # the far layer sits beyond the focus: soft, not mush
        if fold() and cine7.on():                         # It2B: the rising page is the subject: hold it in focus
            sig *= 1 - 0.7 * seg(t, 5.3, 5.9) * (1 - seg(t, 6.75, 7.1))
        f = cv2.GaussianBlur(f, (0, 0), sig)
        base = f[..., :3] + base * (1 - f[..., 3:4])
    return render_over(cam, stand, base, fog=fog)
