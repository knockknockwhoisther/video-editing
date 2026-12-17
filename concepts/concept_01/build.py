"""CONCEPT 01 — THE LINE.  Swiss editorial on paper; one red vector line runs through the film.
Every shot is chosen for a real straight line inside it (track edge, kerb, barrier, lean axis), measured
with Hough detection, and the photo is rotated + camera-stabilised so that line lies exactly on the red line.
Cuts are graphic match cuts along the line.  Usage: python3 build.py [e1 e2 e3] [--stills]"""
import os, sys, functools
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
import cx
from cx import P, Vec, B, ease_out, ease_in, smoothstep

HERE = os.path.dirname(os.path.abspath(__file__))
GR = os.path.join(HERE, "graphics")
PAPER, INK, RULE = cx.hexc("#EEECE6"), cx.hexc("#141414"), cx.hexc("#D8D4CB")
RED = cx.RED


def ease_io(u):
    u = float(np.clip(u, 0, 1))
    return u * u * (3 - 2 * u)


def grade(img):
    return cx.contrast(cx.sat(img, 0.86), 1.06)


def page(t, grid_in=0.0):
    c = cx.blank(PAPER)
    a = smoothstep(grid_in, grid_in + 0.4, t) * 0.55
    if a > 0:  # 12-column hairline grid + baseline rules: the design system made visible
        v = Vec()
        p = Vec.paint(RULE, a, stroke=max(1.0, P(1.4)))
        for i in range(13):
            x = P(72 + i * 78)
            v.line((x, 0), (x, cx.OH), p)
        for j in range(0, 1920, 96):
            v.line((0, P(j)), (cx.OW, P(j)), Vec.paint(RULE, a * 0.45, stroke=max(1.0, P(1))))
        v.over(c)
    return c


# ------------------------------------------------------------------ shots with measured lines
# (a, z, ref_t, feature segment (x1, y1, x2, y2) in ref-frame source px, label)
SHOTS = {
    "edge855": (855.6, 856.85, 855.7, (277, 224, 434, 146), "TRACK EDGE"),
    "kerb631": (630.8, 633.6, 631.0, (358, 263, 587, 219), "KERB"),
    "edge244": (244.0, 246.8, 244.4, (0, 108, 535, 4), "TRACK EDGE"),
    "line112": (112.0, 114.0, 112.4, (70, 195, 250, 226), "PAINTED LINE"),
    "rail666": (666.0, 668.0, 666.2, (78, 3, 453, 52), "BARRIER"),
}


@functools.lru_cache(maxsize=16)
def stab(key):
    a, z, ref, seg, _ = SHOTS[key]
    return cx.stabilise(a, z, ref_t=ref, cache=os.path.join(GR, f"stab_{key}.json"))


def feat_angle(seg):
    x1, y1, x2, y2 = seg
    return float(np.degrees(np.arctan2(y2 - y1, x2 - x1)))


def photo_on_line(key, t_src, line_pt, line_ang, scale, along=0.0):
    """Affine (source frame at t_src -> output px) so the shot's measured line lies on the page line
    through line_pt (design px) at line_ang (atan2 degrees, y down), stabilised against camera motion."""
    a, z, ref, seg, _ = SHOTS[key]
    ts, Hs = stab(key)
    Hm = cx.interp_H(ts, Hs, t_src)[:2]                      # frame -> ref frame
    mid = ((seg[0] + seg[2]) / 2, (seg[1] + seg[3]) / 2)
    d = line_ang - feat_angle(seg)
    u = np.array([np.cos(np.radians(line_ang)), np.sin(np.radians(line_ang))])
    dst = (np.array(line_pt) + u * along) * cx.S
    T = cx.affine(scale * cx.S, -d, mid, dst)                 # ref -> page
    return cx.compose(T, Hm)


def corners(M):
    pts = np.array([[0, 0, 1], [640, 0, 1], [640, 268, 1], [0, 268, 1]], np.float64).T
    return (np.asarray(M) @ pts).T


def crop_marks(v, M, col=INK, alpha=0.9):
    cs = corners(M)
    p = Vec.paint(col, alpha, stroke=max(1.0, P(1.6)))
    for i in range(4):
        c, nxt, prv = cs[i], cs[(i + 1) % 4], cs[(i - 1) % 4]
        for o in (nxt, prv):
            d = (c - o) / (np.linalg.norm(c - o) + 1e-9)
            v.line(c + d * P(10), c + d * P(34), p)


def line_through(v, pt, ang, paint, p0=0.0, p1=1.0, length=2600):
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    a_ = (np.array(pt) - u * length / 2) * cx.S
    b_ = (np.array(pt) + u * length / 2) * cx.S
    path = cx.path_from([a_, b_])
    v.stroke_progress(path, paint, p0, p1)


def type_on_line(canvas, text, pt, ang, size, t_in, t, photo_alpha, wght=800, side=-1, offset=0.0, color_paper=None):
    """Set `text` with its baseline ON the line (rotated), letters rising out of the line one by one.
    Colour flips ink <-> paper where the type crosses a photo (editorial knockout)."""
    if t < t_in:
        return
    f = cx.font(cx.INTER, size, wght)
    v = Vec()
    u = np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang))])
    o = (np.array(pt) + u * offset) * cx.S
    capH = f.getMetrics().fCapHeight

    def pg(i, ch):
        k = ease_out((t - t_in - i * 0.045) / 0.22, 4)
        return 0.0, (1 - k) * capH * 1.05, 1.0 if k > 0 else 0.0
    v.c.save()
    v.c.rotate(float(ang), float(o[0]), float(o[1]))
    v.c.clipRect(cx.skia.Rect.MakeLTRB(float(o[0] - 4000), float(o[1] - 4000), float(o[0] + 4000), float(o[1] + 0.5)))
    v.text(text, o[0], o[1], f, Vec.paint(INK), anchor=(0, 1), tracking=-0.02, per_glyph=pg)
    v.c.restore()
    m = v.alpha()[..., None]
    pa = photo_alpha[..., None]
    col = INK * (1 - pa) + (color_paper if color_paper is not None else PAPER) * pa
    canvas[:] = canvas * (1 - m) + col * m


def mono(v, s, x, y, size=22, col=INK, alpha=1.0, anchor=(0, 0), rotate=0.0, chars=None):
    f = cx.font(cx.PLEX, size)
    if chars is not None:
        s = s[:max(0, int(chars))]
    v.text(s, P(x), P(y), f, Vec.paint(col, alpha), anchor=anchor, rotate=rotate)


def tc(sec):
    m, s = divmod(sec, 60)
    return f"{int(m):02d}:{s:05.2f}"


# ================================================================== E1  CONTINUATION
E1_DUR, E1_S0 = 5.6, cx.SONG_DROP - 1.0   # drop lands at local 1.0
def lb(k):  # local beat k (0 = drop)
    return 1.0 + cx.BEAT * k


LINE_PT, LINE_ANG = (540, 1000), -18.0
E1_CUTS = [  # (t_in, t_out, shot, src_t at t_in, src speed, scale, along)
    (lb(0), lb(2), "edge855", 855.70, 0.55, 2.35, -60),
    (lb(2), lb(3), "kerb631", 631.10, 0.80, 2.15, 80),
    (lb(3), lb(4), "edge244", 244.40, 0.80, 1.55, -140),
    (lb(4), lb(4.5), "line112", 112.40, 1.0, 2.30, 40),
    (lb(4.5), lb(5), "rail666", 666.20, 1.0, 1.75, -40),
    (lb(5), lb(5.5), "kerb631", 632.30, 1.0, 3.10, 160),
    (lb(5.5), lb(6), "edge244", 245.50, 1.0, 2.60, -200),
]


def e1(t, ctx):
    c = page(t, 0.0)
    v = Vec()
    # the line draws itself before the drop
    pr = ease_io((t - 0.15) / 0.8)
    pa = np.zeros((cx.OH, cx.OW), np.float32)
    cur = None
    for (t0, t1, key, st, sp, sc, al) in E1_CUTS:
        if t0 <= t < t1:
            cur = (t0, key, st + (t - t0) * sp, sc, al)
    if cur:
        t0, key, st, sc, al = cur
        a, z, _, seg, lab = SHOTS[key]
        M = photo_on_line(key, st, LINE_PT, LINE_ANG, sc, al)
        rgb, m = cx.place(cx.src_u8(a, z, st, smooth=(key == "edge855")), M)
        k = ease_out((t - t0) / 0.10, 3)          # photo lands: 4% scale settle
        rgb = grade(rgb)
        c[:] = c * (1 - m[..., None]) + rgb * m[..., None]
        pa = m
        crop_marks(v, M)
        cs = corners(M)
        lo = cs[np.argmax(cs[:, 1])]
        mono(v, f"SRC {tc(st)}   {lab} {abs(feat_angle(seg)):.1f}° → {abs(LINE_ANG):.1f}°",
             lo[0] / cx.S + 10, lo[1] / cx.S + 16, 24, chars=(t - t0) * 90)
    line_through(v, LINE_PT, LINE_ANG, Vec.paint(RED, 1.0, stroke=P(5)), 0.0, pr)
    # header
    mono(v, "THE LINE", 72, 72, 24, chars=(t - 0.05) * 30)
    mono(v, "01 / CONTINUATION", 72, 104, 24, alpha=0.55, chars=(t - 0.2) * 30)
    mono(v, f"F {ctx.frame:04d}", 1008, 72, 24, anchor=(1, 0))
    v.over(c)
    # one word at a time on the same baseline: ONE (beat 1), then LINE replaces it (beat 3)
    if t < lb(3):
        type_on_line(c, "ONE", LINE_PT, LINE_ANG, 300, lb(1), t, pa, offset=-500)
    else:
        type_on_line(c, "LINE", LINE_PT, LINE_ANG, 300, lb(3), t, pa, offset=-500)
    # end: the full stop is a red dot sitting exactly on the line, after LINE
    if t >= lb(6):
        f = cx.font(cx.INTER, 300, 800)
        w = cx.glyph_layout("LINE", f, -0.02)[1] / cx.S
        v2 = Vec()
        u = np.array([np.cos(np.radians(LINE_ANG)), np.sin(np.radians(LINE_ANG))])
        p = (np.array(LINE_PT) + u * (-500 + w + 46)) * cx.S
        v2.circle(p[0], p[1], P(24) * ease_out((t - lb(6)) / 0.12, 3), Vec.paint(RED))
        v2.over(c)
    return c


def e1_sound(path):
    s = cx.Sound(E1_DUR, E1_S0)
    s.fx(0.12, cx.A.riser(0.85, seed=12), -18)
    s.fx(lb(0), cx.A.sub_impact(1.2, f0=70, f1=36), -10)
    for (t0, t1, key, st, sp, sc, al) in E1_CUTS:
        s.fx(t0, cx.A.tick(0.07, seed=int(t0 * 10)), -12)
        s.eng(t0, st, min(t1 - t0, 0.9), -14)
    s.fx(lb(6), cx.A.ping(0.9, f=1318), -10)
    env = lambda tt: np.where(tt < 1.0, 0.5, 1.0)
    return s.write(path, music_env=env)


# ================================================================== E2  MEASURE
E2_DUR, E2_S0 = 4.6, cx.B(16) - 0.5        # beat grid at local 0.5 + k*BEAT
def mb(k):
    return 0.5 + cx.BEAT * k


@functools.lru_cache(maxsize=1)
def lean_tracks():
    h = cx.track(244.0, 246.8, 244.4, (384, 62, 54, 54), cache=os.path.join(GR, "track_244_helmet.json"))
    w = cx.track(244.0, 246.8, 244.4, (205, 170, 70, 55), cache=os.path.join(GR, "track_244_tyre.json"))
    def sm(tr, k=5):
        arr = np.array(tr); out = arr.copy()
        for i in (1, 2):
            out[:, i] = np.convolve(np.pad(arr[:, i], k // 2, mode="edge"), np.ones(k) / k, "valid")
        return [tuple(r) for r in out]
    return sm(h), sm(w)


def lean_pts(t_src):
    h, w = lean_tracks()
    hx, hy, _, _ = cx.interp_track(h, t_src)
    wx, wy, ww, wh = cx.interp_track(w, t_src)
    return np.array([hx, hy]), np.array([wx, wy + wh / 2 - 8])   # helmet, contact patch (source px)


def e2(t, ctx):
    c = page(t, 0.0)
    v = Vec()
    # time: plays 244.30 -> 246.60, freezes on the last beat
    st = 244.30 + min(t, mb(6)) * (2.30 / mb(6))
    # re-crop on the beat: whole bike -> contact patch -> helmet (zoom about a tracked point)
    helm, cont = lean_pts(st)
    stage = 0 if t < mb(2) else (1 if t < mb(4) else 2)
    box = (72, 380, 936, 640)                       # photo box (design px)
    zoom = [2.25, 3.3, 3.9][stage]
    focus = [(helm + cont) / 2, cont + np.array([30, -40]), helm + np.array([-40, 30])][stage]
    centre = np.array([box[0] + box[2] / 2, box[1] + box[3] / 2])
    M = cx.affine(zoom * cx.S, 0, focus, centre * cx.S)
    rgb, m = cx.place(cx.src_u8(244.0, 246.8, st, smooth=True), M)
    clipm = np.zeros_like(m); x0, y0, x1, y1 = [int(P(q)) for q in (box[0], box[1], box[0] + box[2], box[1] + box[3])]
    clipm[y0:y1, x0:x1] = 1
    land = ease_out((t - [0, mb(2), mb(4)][stage]) / 0.12, 3)
    m = m * clipm
    c[:] = c * (1 - m[..., None]) + grade(rgb) * m[..., None]
    crop_marks(v, np.array([[box[2] / 640 * cx.S, 0, P(box[0])], [0, box[3] / 268 * cx.S, P(box[1])]]))
    # the measurement, in output px
    hp = (M @ np.array([*helm, 1])); cp = (M @ np.array([*cont, 1]))
    ax = hp - cp; L = np.linalg.norm(ax); ax_u = ax / L
    lean = float(np.degrees(np.arctan2(ax[0], -ax[1])))
    draw = ease_io((t - 0.15) / 0.5)
    red = Vec.paint(RED, 1, stroke=P(4))
    v.line(cp - ax_u * P(2600) * draw, cp + ax_u * P(2600) * draw, red)                 # lean axis, off the photo
    dash = Vec.paint(INK, 0.8, stroke=max(1.0, P(2)))
    dash.setPathEffect(cx.skia.DashPathEffect.Make([P(14), P(10)], 0))
    v.line(cp, cp + np.array([0, -P(1500)]) * draw, dash)                               # vertical reference
    r = P(260) * (1 + 0.2 * stage)
    arc = cx.skia.Path(); arc.addArc(cx.skia.Rect.MakeXYWH(cp[0] - r, cp[1] - r, 2 * r, 2 * r), -90, lean * draw)
    v.c.drawPath(arc, Vec.paint(RED, 1, stroke=P(3)))
    for deg in range(0, 61, 5):                                                          # protractor ticks
        th = np.radians(deg - 90); L2 = P(26 if deg % 15 == 0 else 13)
        p0 = cp + np.array([np.cos(th), np.sin(th)]) * r
        v.line(p0, p0 + np.array([np.cos(th), np.sin(th)]) * L2, Vec.paint(INK, 0.85 * draw, stroke=max(1.0, P(2))))
        if deg % 15 == 0:
            q = cp + np.array([np.cos(th), np.sin(th)]) * (r + P(50))
            v.text(f"{deg}", q[0], q[1], cx.font(cx.PLEX, 22), Vec.paint(INK, draw), anchor=(0.5, 0.5))
    v.circle(*cp, P(9), Vec.paint(RED)); v.circle(*hp, P(9), Vec.paint(RED))
    # readout: big numerals on the paper below the photo
    val = lean  # frozen with the picture after the last beat
    v.text(f"{val:04.1f}°", P(72), P(1120), cx.font(cx.INTER, 330, 800), Vec.paint(INK), anchor=(0, 0), tracking=-0.03)
    mono(v, "LEAN ANGLE — MEASURED IN FRAME, HELMET TO CONTACT PATCH", 72, 1500, 24)
    mono(v, f"SRC {tc(st)}   TRACKED: CSRT x2   {['WHOLE BIKE', 'CONTACT PATCH', 'HELMET'][stage]}", 72, 1540, 24, alpha=0.6)
    mono(v, "THE LINE", 72, 72, 24); mono(v, "02 / MEASURE", 72, 104, 24, alpha=0.55)
    mono(v, f"F {ctx.frame:04d}", 1008, 72, 24, anchor=(1, 0))
    v.over(c)
    # LEAN, set along the axis on the paper above the photo, rotating with the bike
    if t >= mb(1):
        f = cx.font(cx.INTER, 210, 900)
        v3 = Vec()
        ang = float(np.degrees(np.arctan2(ax_u[1], ax_u[0])))
        o = cp + ax_u * P(400)
        k = ease_out((t - mb(1)) / 0.25, 4)
        v3.text("LEAN", o[0], o[1], f, Vec.paint(INK), anchor=(0, 1), rotate=ang, tracking=0.02 + 0.3 * (1 - k))
        mm = v3.alpha()[..., None]
        col = INK * (1 - m[..., None]) + PAPER * m[..., None]
        c[:] = c * (1 - mm) + col * mm
    return c




def e2_sound(path):
    s = cx.Sound(E2_DUR, E2_S0)
    s.eng(0.0, 244.30, 2.9, -10)
    for k in (0, 2, 4, 6):
        s.fx(mb(k), cx.A.tick(0.08, seed=30 + k), -9)
    for k in range(0, 12):
        s.fx(mb(k / 2) + 0.02, cx.A.ping(0.12, f=2637, seed=40 + k), -26)
    s.fx(mb(6), cx.A.ping(1.2, f=1318, seed=49), -10)
    return s.write(path)


# ================================================================== E3  LINE -> LOGO
E3_DUR, E3_S0 = 4.6, 33.724 - 3.0           # the reel's music stop lands at local 3.0
def eb(k):
    return 3.0 - cx.BEAT * k                 # eb(0)=3.0 slam, eb(1)=2.39 ...


LOGO_X, LOGO_W = 110, 860
LOGO_Y = 1000 - 0.549 * LOGO_W / 2
SLANT = -62.2


def e3(t, ctx):
    c = page(t, -1.0)
    v = Vec()
    pa = np.zeros((cx.OH, cx.OW), np.float32)
    lp = LINE_PT
    # 1) the kerb photo on the line, 2) it collapses into the line
    if t < eb(4) + 0.30:
        st = 631.40 + t * 0.8
        M = photo_on_line("kerb631", st, lp, LINE_ANG, 2.2, 0)
        sq = 1.0 - ease_in((t - eb(4)) / 0.30, 3) if t > eb(4) else 1.0
        if sq < 1.0:   # squash perpendicular to the line, about the line
            th = np.radians(LINE_ANG); R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
            N = R @ np.diag([1.0 + 0.6 * (1 - sq), max(sq, 1e-3)]) @ R.T
            pp = np.array(lp) * cx.S
            M = cx.compose(np.hstack([N, (pp - N @ pp)[:, None]]), M)
        rgb, m = cx.place(cx.src_u8(630.8, 633.6, st), M)
        c[:] = c * (1 - m[..., None]) + grade(rgb) * m[..., None]; pa = m
        if sq > 0.6:
            crop_marks(v, M)
        line_through(v, lp, LINE_ANG, Vec.paint(RED, 1, stroke=P(5)))
    else:
        # 3) the line swings to the logo's own slant and slides onto shard A's left edge
        cont, ar = cx.logo_contours()
        A = cont["A"][0][0] * LOGO_W + np.array([LOGO_X, LOGO_Y])
        # shard A's long left side: the two points with min x+y*cot
        left_pt = A[np.argmin(A[:, 0] + A[:, 1] * 0.0)]
        k = ease_io((t - eb(4) - 0.30) / (eb(3) - eb(4) - 0.30 + 0.25))
        ang = LINE_ANG + (SLANT - LINE_ANG) * k
        pt = np.array(lp) + (np.array([LOGO_X + 0.12 * LOGO_W, LOGO_Y + 0.2 * LOGO_W]) - np.array(lp)) * k
        fade = 1 - smoothstep(eb(2), eb(1), t)
        line_through(v, pt, ang, Vec.paint(RED, max(fade, 0.0) * 0.999 + 1e-3, stroke=P(5 - 2 * k)))
        # 4) a pen traces the four shard outlines, one shard per half beat; each fills ink when closed
        order = "ABCD"
        t_tr0, t_tr1 = eb(3), eb(1)
        for i, kname in enumerate(order):
            a_ = t_tr0 + (t_tr1 - t_tr0) * i / 4; z_ = a_ + (t_tr1 - t_tr0) / 4
            if t < a_:
                continue
            path = cx.logo_path(kname, P(LOGO_X), P(LOGO_Y), P(LOGO_W))
            pr = ease_io((t - a_) / (z_ - a_))
            if t >= z_ + 0.04:
                v.c.drawPath(path, Vec.paint(INK))
            ol = 1 - smoothstep(z_ + 0.05, z_ + 0.25, t)
            if ol > 0:
                v.stroke_progress(path, Vec.paint(RED, ol, stroke=P(4), join="round"), 0, pr)
        if t >= eb(0):  # 5) slam: wordmark in red, wiped in along the line's direction
            u = ease_out((t - eb(0)) / 0.12, 3)
            v.c.save()
            v.c.clipRect(cx.skia.Rect.MakeXYWH(0, 0, cx.OW * u, cx.OH))
            v.c.drawPath(cx.logo_path("W", P(LOGO_X), P(LOGO_Y), P(LOGO_W)), Vec.paint(RED))
            v.c.restore()
            # the line returns: hairline along shard A's slant, through the whole page
            line_through(v, (LOGO_X + 0.115 * LOGO_W, LOGO_Y + 0.27 * LOGO_W), SLANT,
                         Vec.paint(RED, 0.9, stroke=P(2)), 0.5 - 0.5 * u, 0.5 + 0.5 * u)
            mono(v, "SLANT 62.2°", LOGO_X + 0.36 * LOGO_W, LOGO_Y - 60, 26, col=RED, chars=(t - eb(0)) * 40)
    mono(v, "THE LINE", 72, 72, 24); mono(v, "03 / RESOLVE", 72, 104, 24, alpha=0.55)
    mono(v, f"F {ctx.frame:04d}", 1008, 72, 24, anchor=(1, 0))
    v.over(c)
    return c


def e3_sound(path):
    s = cx.Sound(E3_DUR, E3_S0)
    s.eng(0.0, 631.40, eb(4) + 0.3, -12)
    s.fx(eb(4), cx.A.whoosh(0.35, seed=70, pan_from=0.3, pan_to=-0.3), -14)
    for i in range(4):
        a_ = eb(3) + (eb(1) - eb(3)) * i / 4
        s.fx(a_, cx.A.riser((eb(1) - eb(3)) / 4, seed=71 + i), -24)
        s.fx(a_ + (eb(1) - eb(3)) / 4 + 0.04, cx.A.tick(0.07, seed=80 + i), -10)
    s.fx(eb(1), cx.A.riser(eb(0) - eb(1), seed=90), -14)
    s.fx(eb(0), cx.A.sub_impact(1.6, seed=91), -3)
    s.fx(eb(0), cx.A.ping(1.4, f=1760, seed=92), -14)
    def prep(m):
        m.cut_after("music", eb(0))
    return s.write(path, prep=prep)


EXPS = {"e1": (e1, E1_DUR, e1_sound, "C01_E1_continuation"),
        "e2": (e2, E2_DUR, e2_sound, "C01_E2_measure"),
        "e3": (e3, E3_DUR, e3_sound, "C01_E3_line_to_logo")}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args or list(EXPS):
        fn, dur, snd, out = EXPS[name]
        if "--stills" in sys.argv:
            ts = np.linspace(0.2, dur - 0.05, 12)
            print(cx.stills(fn, ts, os.path.join(GR, f"{out}_stills.jpg"), cols=6))
            continue
        wav = os.path.join(GR, f"{out}.wav")
        print(name, "audio", snd(wav))
        cx.render(fn, dur, os.path.join(HERE, f"{out}.mp4"), wav, grain_amt=0.018)
