"""CONCEPT 03 — PRINT RUN.  The race as an underground fanzine, printed live to the beat of the track.
Everything is physical: newsprint, two-ink risograph separations (fluoro pink + blue) with misregistration,
xerox toner, torn edges, tape, ransom-note headlines cut from mismatched fonts, a photocopier scan bar,
and footage that runs in stop-motion on twos (12 fps) with paper jitter.
Usage: python3 build.py [e1 e2 e3] [--stills]"""
import os, sys, functools
import numpy as np, cv2, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
import cx
from cx import P, Vec, ease_out, ease_in, smoothstep

HERE = os.path.dirname(os.path.abspath(__file__))
GR = os.path.join(HERE, "graphics")
os.makedirs(GR, exist_ok=True)
NEWS = cx.hexc("#EEE6D2")
PAPER_W = cx.hexc("#F7F4EC")
PINK = cx.hexc("#FF48B0")
BLUE = cx.hexc("#0078BF")
YELL = cx.hexc("#FFE800")
TONER = cx.hexc("#1B1A19")
FPS_STOP = 12


def held(t):
    """Stop motion on twos: the held-frame index and its time."""
    k = int(t * FPS_STOP)
    return k, k / FPS_STOP


def rng(*seed):
    return np.random.default_rng(abs(hash(seed)) % (2 ** 32))


# ------------------------------------------------------------------ paper + print processes
@functools.lru_cache(maxsize=2)
def table():
    """Newsprint table texture: base tone, blotches, fibres."""
    r = np.random.default_rng(7)
    h, w = cx.OH, cx.OW
    low = cv2.resize(r.random((12, 7)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    fine = cv2.GaussianBlur(r.random((h, w)).astype(np.float32), (0, 0), 0.7)
    base = NEWS * (0.94 + 0.06 * low[..., None]) * (0.97 + 0.03 * fine[..., None])
    v = Vec()
    for _ in range(260):
        x, y = r.random() * w, r.random() * h
        a = r.random() * np.pi; L = P(10 + 40 * r.random())
        v.line((x, y), (x + np.cos(a) * L, y + np.sin(a) * L), Vec.paint((0.55, 0.5, 0.42), 0.10, stroke=max(0.6, P(1.2))))
    base = v.over(base.astype(np.float32).copy())
    return base


def dither(d, seed, grain=1.0):
    """Stochastic riso-style dither of an ink density map (0..1) -> ink coverage with grain."""
    r = rng("dither", seed)
    n = r.random(d.shape).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.6 * grain)
    n = (n - n.min()) / (n.max() - n.min() + 1e-6)
    cov = smoothstep(n - 0.18, n + 0.18, d)
    return cv2.GaussianBlur(cov.astype(np.float32), (0, 0), 0.5)


def riso(img, seed, inks=(BLUE, PINK), mis=(0.0, 0.0), paper=PAPER_W):
    """Two-ink risograph separation. Ink 1 carries the shadows, ink 2 the mids and warm tones.
    Inks multiply onto the paper; ink 2 is misregistered by `mis` px."""
    L = cx.contrast(img @ cx.LUMA, 1.35, 0.5)
    warm = np.clip(img[..., 0] - img[..., 2] + 0.1, 0, 1)
    d1 = np.clip((0.62 - L) * 2.2, 0, 1)
    d2 = np.clip((0.88 - L) * 1.25 + warm * 0.6, 0, 1) * 0.85
    c1 = dither(d1, (seed, 1))
    c2 = dither(d2, (seed, 2))
    if mis != (0.0, 0.0):
        M = np.float32([[1, 0, mis[0]], [0, 1, mis[1]]])
        c2 = cv2.warpAffine(c2, M, (c2.shape[1], c2.shape[0]), borderMode=cv2.BORDER_CONSTANT)
    out = paper * (1 - c1[..., None] * (1 - inks[0])) * (1 - c2[..., None] * (1 - inks[1]))
    return out.astype(np.float32)


def xerox(img, seed, gen=1, paper=PAPER_W):
    """Photocopy: hard toner threshold, speckle, edge dirt. `gen` = copy generation (gets harsher)."""
    L = img @ cx.LUMA
    L = cv2.GaussianBlur(L, (0, 0), 0.4 + 0.25 * gen)
    thr = float(np.percentile(L, 52)) - 0.015 * gen   # adaptive: about half the sheet takes toner
    tn = smoothstep(thr + 0.06 / gen, thr - 0.06 / gen, L)
    r = rng("xerox", seed, gen)
    speck = (r.random(L.shape) < 0.004 * gen).astype(np.float32)
    speck = cv2.dilate(speck, np.ones((2, 2), np.uint8))
    holes = (r.random(L.shape) < 0.02 * gen).astype(np.float32)
    tn = np.clip(tn - holes * 0.7 + speck, 0, 1)
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.clip(1 - np.minimum.reduce([xx, yy, w - xx, h - yy]) / (0.06 * w), 0, 1) ** 2
    tn = np.clip(tn + edge * r.random(L.shape) * 0.35 * gen, 0, 1)
    return (paper * (1 - tn[..., None]) + TONER * tn[..., None]).astype(np.float32)


def torn_path(w, h, seed, amp=None, sides=(1, 1, 1, 1)):
    """Rectangle centred on 0 with torn (fractal noise) edges on the chosen sides (top, right, bottom, left)."""
    r = rng("torn", seed)
    amp = P(7) if amp is None else amp
    def edge(n):
        x = np.zeros(n)
        for octv, a in ((4, 1.0), (12, 0.5), (40, 0.25), (120, 0.12)):
            ctrl = r.standard_normal(octv + 2)
            x += np.interp(np.linspace(0, octv + 1, n), np.arange(octv + 2), ctrl) * a
        return x / 1.6 * amp
    pts = []
    n = 90
    for (x0, y0, x1, y1, nx, ny, on) in ((-w / 2, -h / 2, w / 2, -h / 2, 0, -1, sides[0]), (w / 2, -h / 2, w / 2, h / 2, 1, 0, sides[1]),
                                         (w / 2, h / 2, -w / 2, h / 2, 0, 1, sides[2]), (-w / 2, h / 2, -w / 2, -h / 2, -1, 0, sides[3])):
        e = edge(n) if on else np.zeros(n)
        for i in range(n):
            u = i / n
            pts.append((x0 + (x1 - x0) * u + nx * e[i], y0 + (y1 - y0) * u + ny * e[i]))
    return cx.path_from(pts, close=True)


def to_skimage(rgb):
    a = np.dstack([(np.clip(rgb, 0, 1) * 255).astype(np.uint8), np.full(rgb.shape[:2], 255, np.uint8)])
    return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.ColorType.kRGBA_8888_ColorType)


def draw_print(v, img, cxy, wh, angle, seed, margin=14, slap=1.0, shadow=0.38, paper=PAPER_W, torn=(1, 1, 1, 1)):
    """A torn print on paper: shadow, paper with margin, the image, at centre cxy (design px), size wh."""
    w, h = P(wh[0]) * slap, P(wh[1]) * slap
    path = torn_path(w, h, seed, sides=torn)
    v.c.save()
    v.c.translate(P(cxy[0]), P(cxy[1])); v.c.rotate(float(angle))
    v.c.save(); v.c.translate(P(6) * slap ** 3, P(10) * slap ** 3)
    v.c.drawPath(path, Vec.paint((0.1, 0.08, 0.05), shadow / slap ** 2, blur=P(10) * slap ** 2))
    v.c.restore()
    v.c.save(); v.c.clipPath(path, skia.ClipOp.kIntersect, True)
    v.c.drawPath(path, Vec.paint(paper))
    if img is not None:
        m = P(margin) * slap
        rect = skia.Rect.MakeLTRB(-w / 2 + m, -h / 2 + m, w / 2 - m, h / 2 - m)
        v.c.drawImageRect(to_skimage(img), rect, skia.SamplingOptions(skia.FilterMode.kLinear))
    v.c.restore()
    v.c.restore()


def print_img(a, z, st, wh, cxy=(0.5, 0.5), zoom=1.0, margin=14):
    w, h = int(P(wh[0] - 2 * margin)), int(P(wh[1] - 2 * margin))
    return cx.foot(a, z, st, w, h, cxy[0], cxy[1], zoom)


def tape(v, cxy, length, angle, seed, alpha=0.62):
    w, h = P(length), P(56)
    path = torn_path(w, h, ("tape", seed), amp=P(3), sides=(0, 1, 0, 1))
    v.c.save(); v.c.translate(P(cxy[0]), P(cxy[1])); v.c.rotate(float(angle))
    v.c.drawPath(path, Vec.paint((0.93, 0.89, 0.78), alpha))
    v.c.drawPath(path, Vec.paint((1, 1, 1), 0.25, stroke=max(1.0, P(1.5))))
    v.c.restore()


RANSOM_FONTS = ["Anton-Regular.ttf", "ArchivoBlack-Regular.ttf", "DMSerifDisplay-Regular.ttf", "RubikMonoOne-Regular.ttf",
                "SpecialElite-Regular.ttf", "BebasNeue-Regular.ttf", "InstrumentSerif-Italic.ttf"]
SCRAPS = [(PAPER_W, TONER), (TONER, PAPER_W), (PINK, TONER), (YELL, TONER), (PAPER_W, PINK), (BLUE, PAPER_W)]


def ransom(v, word, x, y, size, t, t_in, step, seed, spacing=0.92):
    """Ransom-note headline: each letter cut from a different font onto its own paper scrap, slapped in on
    successive 8th notes, each slightly rotated and jittered on the 12 fps stop-motion clock."""
    r = rng("ransom", seed)
    xx = x
    hk, _ = held(t)
    for i, ch in enumerate(word):
        fn = RANSOM_FONTS[r.integers(len(RANSOM_FONTS))]
        bg, fg = SCRAPS[r.integers(len(SCRAPS))]
        sz = size * (0.82 + 0.36 * r.random())
        ang = (r.random() - 0.5) * 16
        dy = (r.random() - 0.5) * size * 0.18
        f = cx.font(fn, sz)
        wch = f.measureText(ch) / cx.S
        ti = t_in + i * step
        if t >= ti:
            k = ease_out((t - ti) / 0.08, 3)
            slap = 1.0 + 0.35 * (1 - k)
            jr = rng("jit", seed, i, hk)
            jx, jy, ja = (jr.random(3) - 0.5) * np.array([P(3), P(3), 0.8])
            pad = sz * 0.14
            bw, bh = wch + 2 * pad, sz * 1.05
            ccx, ccy = xx + wch / 2, y + dy
            path = torn_path(P(bw) * slap, P(bh) * slap, ("scrap", seed, i), amp=P(2.5))
            v.c.save(); v.c.translate(P(ccx) + jx, P(ccy) + jy); v.c.rotate(float(ang + ja))
            v.c.save(); v.c.translate(P(4), P(6))
            v.c.drawPath(path, Vec.paint((0.1, 0.08, 0.05), 0.35, blur=P(6)))
            v.c.restore()
            v.c.drawPath(path, Vec.paint(bg))
            m = f.getMetrics()
            v.c.scale(slap, slap)
            v.c.drawString(ch, float(-P(wch) / 2), float(m.fCapHeight / 2 if m.fCapHeight > 0 else P(sz) * 0.35), f, Vec.paint(fg))
            v.c.restore()
        xx += wch * spacing + size * 0.12


def typewriter(v, s, x, y, size, col=TONER, chars=None, alpha=0.9):
    if chars is not None:
        s = s[:max(0, int(chars))]
    v.text(s, P(x), P(y), cx.font("SpecialElite-Regular.ttf", size), Vec.paint(col, alpha))


# ------------------------------------------------------------------ physical sounds (synthesised)
SR = cx.A.SR


def paper_slap(seed=0, dur=0.18):
    n = int(dur * SR); t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    x = r.standard_normal(n) * np.exp(-t * 38)
    x = cx.A._bp(x.astype(np.float32), 300, 5000) * 1.4 + np.sin(2 * np.pi * 90 * t) * np.exp(-t * 30) * 0.6
    return cx.A.stereo(x.astype(np.float32) * 0.8, (r.random() - 0.5) * 0.6)


def tape_rip(seed=0, dur=0.42):
    n = int(dur * SR); t = np.arange(n) / SR
    r = np.random.default_rng(seed)
    crack = (r.random(n) < 0.02 + 0.06 * (t / dur)).astype(np.float32) * r.standard_normal(n)
    x = cx.A._bp(crack.astype(np.float32), 1200, 9000) * np.sin(np.pi * t / dur) ** 0.5
    return cx.A.stereo(x * 0.9)


def copier(dur=0.6, seed=0):
    n = int(dur * SR); t = np.arange(n) / SR
    motor = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.15 + np.sin(2 * np.pi * 55 * t) * 0.3
    r = np.random.default_rng(seed)
    hiss = cx.A._bp(r.standard_normal(n).astype(np.float32), 2000, 7000) * 0.35
    env = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05)
    clunk = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 25)
    return cx.A.stereo(((motor + hiss) * env + clunk).astype(np.float32) * 0.7)


def stamp_thump(seed=0):
    n = int(0.5 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (60 + 80 * np.exp(-t * 30)) * t) * np.exp(-t * 9) + cx.A._bp(
        np.random.default_rng(seed).standard_normal(n).astype(np.float32), 800, 4000) * np.exp(-t * 60) * 0.6
    return cx.A.stereo(np.tanh(x * 1.5).astype(np.float32) * 0.9)


# ================================================================== E1  PASTE-UP
E1_DUR, E1_S0 = 5.2, cx.SONG_DROP - 0.6
def pb(k):
    return 0.6 + cx.BEAT * k


PRINTS1 = [  # t_in, (a, z, st0), kind, centre, size, angle, inks / gen, zoom, cxy
    (pb(0), (279.2, 281.6, 279.55), "riso", (560, 520), (1000, 640), -4.0, (BLUE, PINK), 1.0, (0.5, 0.6)),
    (pb(1), (149.6, 150.8, 149.8), "xerox", (300, 1240), (560, 760), 7.0, 1, 1.6, (0.47, 0.55)),
    (pb(2), (489.0, 491.0, 489.6), "riso", (720, 1090), (640, 460), -9.0, (TONER, PINK), 1.0, (0.65, 0.5)),
    (pb(5), (649.6, 651.0, 649.9), "xerox", (640, 1640), (820, 420), 3.0, 2, 1.0, (0.5, 0.6)),
]


def e1(t, ctx):
    c = table().copy()
    v = Vec()
    hk, ht = held(t)
    for i, (ti, (a, z, st0), kind, cxy, wh, ang, ink, zm, fc) in enumerate(PRINTS1):
        if t < ti:
            continue
        k = ease_out((t - ti) / 0.07, 3)
        slap = 1.0 + 0.10 * (1 - k)
        st = st0 + max(0.0, ht - ti) * 0.9
        img = print_img(a, z, st, wh, fc, zm)
        jr = rng("j", i, hk)
        mis = (0.0, 0.0)
        if kind == "riso":
            beat_k = ((t - 0.6) % cx.BEAT) / cx.BEAT
            mis = (P(10) * (1 - ease_out(beat_k, 3)) + P(3), P(-4))
            img = riso(img, (i, hk), ink, mis)
        else:
            img = xerox(img, (i, hk), ink)
        jx, jy = (jr.random(2) - 0.5) * 3
        draw_print(v, img, (cxy[0] + jx, cxy[1] + jy), wh, ang + (jr.random() - 0.5) * 0.4, ("p1", i), slap=slap)
    # tape over the corners
    for j, (tt, pos, L, an) in enumerate([(0.05, (140, 230), 300, -38), (pb(3), (960, 820), 260, 52),
                                         (pb(3) + 0.15, (120, 980), 240, 30), (pb(6), (900, 1440), 300, -20)]):
        if t >= tt:
            tape(v, pos, L * min(1, ease_out((t - tt) / 0.12, 2)), an, ("t1", j))
    ransom(v, "FLAT", 110, 300, 170, t, pb(3), cx.BEAT / 2, seed=11)
    ransom(v, "OUT", 520, 760, 190, t, pb(5), cx.BEAT / 2, seed=12)
    typewriter(v, "issue no. 6 — printed at race speed", 72, 1870, 26, chars=(t - pb(1)) * 30)
    v.over(c)
    return c


def e1_sound(path):
    s = cx.Sound(E1_DUR, E1_S0)
    s.fx(0.05, tape_rip(1), -10)
    for i, p in enumerate(PRINTS1):
        s.fx(p[0], paper_slap(10 + i), -4)
        s.eng(p[0], p[1][2], 0.6, -16)
    for i in range(4):
        s.fx(pb(3) + i * cx.BEAT / 2, paper_slap(30 + i, 0.12), -9)
    for i in range(3):
        s.fx(pb(5) + i * cx.BEAT / 2, paper_slap(40 + i, 0.12), -9)
    s.fx(pb(3), tape_rip(2), -12); s.fx(pb(6), tape_rip(3), -12)
    env = lambda tt: np.where(tt < 0.6, 0.35, 1.0)
    return s.write(path, music_env=env)


# ================================================================== E2  PHOTOCOPIER
E2_DUR, E2_S0 = 4.6, cx.B(16) - 0.3
def qb(k):
    return 0.3 + cx.BEAT * k


SCAN1 = (qb(2), qb(3))      # bar sweeps down: riso head-on -> xerox knee
SCAN2 = (qb(5), qb(6))      # bar sweeps up: xerox -> riso rain


def full_print(t, which):
    hk, ht = held(t)
    W_, H_ = cx.OW - int(P(80)), cx.OH - int(P(120))
    if which == "A":
        img = cx.foot(719.6, 723.6, 720.3 + ht * 0.6, W_, H_, 0.5, 0.52)
        bk = ((t - 0.3) % cx.BEAT) / cx.BEAT
        return riso(img, ("A", hk), (BLUE, PINK), (P(22) * (1 - ease_out(bk, 3)), P(8) * (1 - ease_out(bk, 3))))
    if which == "B":
        gen = 1 + max(0, int((t - SCAN1[1]) // cx.BEAT)) * 1 + 0
        z = 1.0 + 0.04 * (gen - 1)
        img = cx.foot(618.6, 621.0, 619.2 + (ht - SCAN1[0]) * 0.6, W_, H_, 0.5, 0.5, z)
        return xerox(img, ("B", hk), min(gen, 4)), gen
    img = cx.foot(127.6, 131.6, 128.2 + (ht - SCAN2[0]) * 0.6, W_, H_, 0.55, 0.5)
    return riso(img, ("C", hk), (TONER, YELL), (P(-18), P(10)))


def e2(t, ctx):
    c = table().copy()
    v = Vec()
    gen = None
    if t < SCAN1[1]:
        img = full_print(t, "A")
        if t >= SCAN1[0]:
            imgB, gen = full_print(t, "B")
            u = ease_in((t - SCAN1[0]) / (SCAN1[1] - SCAN1[0]), 1.4)
            yb = int(u * img.shape[0])
            img = img.copy(); img[:yb] = imgB[:yb]
            bar_y = yb
        else:
            bar_y = None
    elif t < SCAN2[0]:
        img, gen = full_print(t, "B"); bar_y = None
    else:
        imgB, gen = full_print(t, "B")
        img = full_print(t, "C") if t >= SCAN2[1] else imgB
        if t < SCAN2[1]:
            imgC = full_print(t, "C")
            u = ease_in((t - SCAN2[0]) / (SCAN2[1] - SCAN2[0]), 1.4)
            yb = int((1 - u) * img.shape[0])
            img = img.copy(); img[yb:] = imgC[yb:]
            bar_y = yb
        else:
            bar_y = None
    hk, _ = held(t)
    jr = rng("e2", hk)
    draw_print(v, img, (540 + (jr.random() - 0.5) * 3, 960 + (jr.random() - 0.5) * 3), (1080 - 80 + 28, 1920 - 120 + 28),
               (jr.random() - 0.5) * 0.5, "e2sheet", margin=14)
    v.over(c)
    if bar_y is not None:   # the copier's light bar: hard core, green-white halo, light spill across the sheet
        yy = np.arange(cx.OH, dtype=np.float32)[:, None]
        y = bar_y + P(60) + 0.5
        core = np.exp(-((yy - y) / P(5)) ** 2)
        halo = np.exp(-((yy - y) / P(60)) ** 2)
        c = np.clip(c + core[..., None] * 1.2 + halo[..., None] * np.array([0.35, 0.55, 0.40], np.float32), 0, 1)
    v2 = Vec()
    if gen:
        typewriter(v2, f"COPY {gen:02d}", 72, 96, 34, chars=99)
    typewriter(v2, "print run / 02 — photocopier", 72, 1880, 26, alpha=0.8)
    v2.over(c)
    return c


def e2_sound(path):
    s = cx.Sound(E2_DUR, E2_S0)
    s.eng(0.0, 720.3, SCAN1[0], -14)
    s.fx(SCAN1[0] - 0.05, copier(SCAN1[1] - SCAN1[0] + 0.1, 1), -6)
    for k in range(3, 5):
        s.fx(qb(k), copier(0.25, 10 + k), -12)
    s.fx(SCAN2[0] - 0.05, copier(SCAN2[1] - SCAN2[0] + 0.1, 2), -6)
    s.eng(SCAN2[1], 128.2, 1.2, -14)
    return s.write(path)


# ================================================================== E3  RISO LOGO
E3_DUR, E3_S0 = 4.6, 33.724 - 2.8
STOP = 2.8
def rb(k):
    return STOP - cx.BEAT * k


SMALL = [(510.0, 511.0, 510.2), (447.0, 448.4, 447.3), (43.6, 48.0, 45.0), (766.0, 767.6, 766.4),
         (101.4, 103.2, 101.8), (902.2, 905.0, 903.0), (263.4, 264.4, 263.8), (630.8, 633.6, 631.6)]
LOGO_W = 880


@functools.lru_cache(maxsize=1)
def logo_m():
    L = cx.G.logo_layer(int(P(LOGO_W)))
    return np.maximum.reduce([L[k] for k in "ABCD"]).astype(np.float32), L["W"].astype(np.float32)


def e3(t, ctx):
    c = table().copy()
    v = Vec()
    hk, ht = held(t)
    # 1) rapid paste-up: eight small prints on 8th notes, building toward the centre
    if t < rb(2) + 0.15:
        r = rng("small")
        for i, (a, z, st) in enumerate(SMALL):
            ti = rb(4) - 0.3 + i * cx.BEAT / 2 - cx.BEAT * 1.5
            if t < ti:
                continue
            ang = (r.random() - 0.5) * 30; pos = (540 + (r.random() - 0.5) * 600, 960 + (r.random() - 0.5) * 1100)
            wh = (420 + r.random() * 200, 300 + r.random() * 160)
            img = print_img(a, z, st + (ht - ti) * 0.8, wh)
            img = riso(img, ("s", i, hk), [(BLUE, PINK), (TONER, PINK), (TONER, YELL)][i % 3], (P(6), P(-3))) if i % 2 == 0 else xerox(img, ("s", i, hk), 2)
            draw_print(v, img, pos, wh, ang, ("s3", i), slap=1 + 0.12 * (1 - ease_out((t - ti) / 0.07, 3)))
    # 2) a clean sheet slaps over everything
    if t >= rb(2):
        k = ease_out((t - rb(2)) / 0.08, 3)
        jr = rng("sheet", hk)
        draw_print(v, None, (540 + (jr.random() - .5) * 2, 960 + (jr.random() - .5) * 2), (1000, 1500), -2.0 + (jr.random() - .5) * 0.3, "sheet3",
                   slap=1 + 0.08 * (1 - k), paper=PAPER_W)
    v.over(c)
    # 3) the print passes: pink wordmark (misregistered), then black toner shards, then registration snaps
    sh, wm = logo_m()
    lh, lw = sh.shape
    ox, oy = int((cx.OW - lw) / 2), int(P(900) - lh / 2)
    if t >= rb(1.5):
        mis = P(16) * (1 - smoothstep(rb(0.5), rb(0), t))
        d = dither(cv2.GaussianBlur(wm, (0, 0), 0.6) * 0.95, ("wm", hk), 1.2) * wm
        cx.paste(c, np.ones((lh, lw, 3), np.float32) * PINK, ox + mis, oy - mis * 0.4, d)
    if t >= rb(1):
        d = dither(cv2.GaussianBlur(sh, (0, 0), 0.6) * 0.97, ("sh", hk), 1.2) * sh
        cx.paste(c, np.ones((lh, lw, 3), np.float32) * TONER, ox, oy, d)
    if t >= STOP:   # 4) the stamp
        v2 = Vec()
        k = ease_out((t - STOP) / 0.06, 3)
        sc = 1.4 - 0.4 * k
        v2.c.save(); v2.c.translate(P(800), P(1330)); v2.c.rotate(-14.0); v2.c.scale(sc, sc)
        ring = Vec.paint(PINK, 0.92, stroke=P(10))
        v2.c.drawCircle(0, 0, P(120), ring)
        v2.c.drawCircle(0, 0, P(96), Vec.paint(PINK, 0.92, stroke=P(3)))
        f = cx.font("RubikMonoOne-Regular.ttf", 92)
        v2.c.drawString("#6", float(-f.measureText("#6") / 2), float(P(33)), f, Vec.paint(PINK, 0.92))
        v2.c.restore()
        a = v2.alpha()
        a = a * dither(np.full(a.shape, 0.86, np.float32), ("stamp",), 1.6)
        c = c * (1 - a[..., None]) + PINK * a[..., None]
        v3 = Vec()
        for j, (tt, pos, L, an) in enumerate([(STOP + 0.30, (150, 300), 280, -40), (STOP + 0.55, (930, 1620), 280, -40)]):
            if t >= tt:
                tape(v3, pos, L * min(1, ease_out((t - tt) / 0.1, 2)), an, ("t3", j))
        typewriter(v3, "print run — 1 of 1", 110, 1610, 28, chars=(t - STOP) * 30)
        v3.over(c)
    return c


def e3_sound(path):
    s = cx.Sound(E3_DUR, E3_S0)
    for i in range(len(SMALL)):
        ti = rb(4) - 0.3 + i * cx.BEAT / 2 - cx.BEAT * 1.5
        if ti >= 0:
            s.fx(ti, paper_slap(60 + i, 0.12), -8)
    s.fx(rb(2), paper_slap(70, 0.25), -3)
    s.fx(rb(1.5) - 0.05, copier(0.32, 5), -8)
    s.fx(rb(1) - 0.05, copier(0.32, 6), -8)
    s.fx(STOP, stamp_thump(1), -2)
    s.fx(STOP, cx.A.sub_impact(1.4, f0=70, f1=35), -8)
    s.fx(STOP + 0.30, tape_rip(7), -10); s.fx(STOP + 0.55, tape_rip(8), -10)
    def prep(m):
        m.cut_after("music", STOP)
    return s.write(path, prep=prep)


EXPS = {"e1": (e1, E1_DUR, e1_sound, "C03_E1_paste_up"),
        "e2": (e2, E2_DUR, e2_sound, "C03_E2_photocopier"),
        "e3": (e3, E3_DUR, e3_sound, "C03_E3_riso_logo")}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args or list(EXPS):
        fn, dur, snd, out = EXPS[name]
        if "--stills" in sys.argv:
            print(cx.stills(fn, np.linspace(0.2, dur - 0.05, 12), os.path.join(GR, f"{out}_stills.jpg"), cols=6))
            continue
        wav = os.path.join(GR, f"{out}.wav")
        print(name, "audio", snd(wav))
        cx.render(fn, dur, os.path.join(HERE, f"{out}.mp4"), wav, grain_amt=0.0)
