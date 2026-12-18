"""ZINDAGI — sections C..G: pirouette → tour (ring wipe), duet page, white-to-white, the floor (turf notation),
the circuit (ground-anchored trail), the stage (title behind the skyline), end card."""
import numpy as np, cv2, math, json, functools
import zcore as Z
from zcore import px, fr
import film_a as A
from film_b import Clip, B

R = Z.ROOT; K = Z.W / 1920.0                       # 1080-space -> render px
TR = json.load(open(f'{R}/analysis/tracks.json'))
GH = {n: {int(k): np.array(v) for k, v in d.items()} for n, d in json.load(open(f'{R}/analysis/ground_H.json')).items()}
SKY_T = {int(k): np.array(v) for k, v in json.load(open(f'{R}/analysis/skyline_T.json')).items()}
P = A.P

def trk(name, f):
    d = TR[name]; ks = sorted(int(k) for k in d)
    f = min(max(f, ks[0]), ks[-1]); f0 = int(math.floor(f)); f1 = min(f0 + 1, ks[-1]); a = f - f0
    p0, p1 = np.array(d[str(f0)]), np.array(d[str(f1)]); return (p0 * (1 - a) + p1 * a)

def Hat(name, f):
    H = GH[name]; ks = sorted(H); f = min(max(f, ks[0]), ks[-1]); f0 = int(math.floor(f)); f1 = min(f0 + 1, ks[-1]); a = f - f0
    return H[f0] * (1 - a) + H[f1] * a

def proj(H, pts):  # 1080-space points through H, then to render px
    q = cv2.perspectiveTransform(np.float32(pts)[None], H)[0]; return q * K

def mono(L, s, pos, size=28, col=Z.PAPER, a=1.0, anchor='ls'):
    L.text(s, pos, size, 'DMMono-Regular.ttf', col, a, anchor, tracking=4)

# ------------------------------------------------------------------ phrase B: pirouette
def wheel_fx(img, loc, n, clip):
    pos, _ = clip.ramp.at(loc)
    if pos > 203: return img
    fade = 1 - Z.ease((pos - 196) / 7)
    c = trk('wheel_S04', pos) * K; L = Z.Layer(); d = Z.ease(loc / 10)
    r = px(330); st = math.radians(200 + loc * 14)
    ang = np.linspace(st, st + math.radians(320) * d, 90)
    pts = np.stack([c[0] + r * np.cos(ang), c[1] + r * 0.55 * np.sin(ang)], 1)
    L.polyline(pts, Z.VERM, 4, fade, dash=(26, 16))
    if d > 0.2: L.arrow(pts[-1], pts[-1] - pts[-3], 30, Z.VERM, 4, fade)
    L.cross(c, 28, Z.VERM, 3, fade * d)
    beat_in = int((n - B(10)) // (B(11) - B(10)))
    for j in range(beat_in + 1):
        a = Z.ease((n - B(10 + j)) / 4) * fade
        ang_j = math.radians(250 + j * 52)
        mono(L, str(j + 1), (c[0] + px(430) * math.cos(ang_j), c[1] + px(250) * math.sin(ang_j)), 34, Z.PAPER, a, 'mm')
    return Z.over(img, L.rgba)

# polar grid for the ring wipe, centred on the spiral well
@functools.lru_cache(maxsize=1)
def polar():
    yy, xx = np.mgrid[0:Z.H, 0:Z.W].astype(np.float32)
    cx, cy = P(2050, 1180); r = np.hypot(xx - cx, yy - cy); th = (np.degrees(np.arctan2(yy - cy, xx - cx)) + 360 + 90) % 360
    return r, th

def ring_wipe(n):
    """f407..: the smoke white-out of the doughnut is opened ring by ring (clock sweeps, alternating) onto the spiral."""
    loc = n - B(13)
    under = Z.grade(Z.retimed(min(214 + 0.25 * loc, 217), 1.0))
    over_img = SPIRAL.render(n)
    r, th = polar(); NR = 5; Rmax = px(2300)
    m = np.zeros((Z.H, Z.W), np.float32); L = Z.Layer()
    for k in range(NR):
        p = Z.ease((loc - k * 1.6) / 7.0)
        if p <= 0: continue
        r0, r1 = Rmax * k / NR, Rmax * (k + 1) / NR
        ang = th if k % 2 == 0 else 360 - th
        sweep = np.clip((p * 361 - ang) / 6.0, 0, 1)      # 6-degree soft edge
        m = np.maximum(m, sweep * ((r >= r0) & (r < r1)))
        if p < 1:  # vermilion hairline at the ring boundary while sweeping
            cx, cy = P(2050, 1180); a0 = math.radians(-90)
            sgn = 1 if k % 2 == 0 else -1
            arc = np.linspace(a0, a0 + sgn * math.radians(360 * p), 120)
            L.polyline(np.stack([cx + r1 * np.cos(arc), cy + r1 * np.sin(arc)], 1), Z.VERM, 3, 0.9 * (1 - p) ** 0.5)
    m = cv2.GaussianBlur(m, (0, 0), px(2.0))[..., None]
    return Z.over(under * (1 - m) + over_img * m, L.rgba)

SPIRAL = Clip(B(13), B(16), 311, [(0, 1.6), (41, 1.4)])

# ------------------------------------------------------------------ phrase C: duet page
def duet(n):
    loc = n - B(18)
    img = Z.solid(Z.PAPER) * A.paper_tooth(); L = Z.Layer()
    L.text('pas de deux', P(160, 215), 84, 'InstrumentSerif-Italic.ttf', Z.INK, Z.ease(loc / 8), 'ls')
    L.text('— duet for two wakes', P(640, 215), 84, 'InstrumentSerif-Regular.ttf', Z.INK, Z.ease((loc - 4) / 8), 'ls')
    mono(L, 'Nº 03 / PHRASE THREE', P(3680, 205), 28, Z.INK, Z.ease(loc / 8) * 0.8, 'rs')
    L.polyline([P(160, 250), P(3680, 250)], Z.INK, 2.2, 0.8)
    panels = [((160, 330, 3520, 690), 524, 0.85, (0.40, 0.50), 1.0, 0, 'जल', 'water — the wake of a rider', '+1'),
              ((160, 1150, 3520, 690), 782, 0.80, (0.50, 0.42), 1.0, B(19) - B(18), 'धूल', 'dust — the wake of a car', '+2')]
    for (x, y, w, h), s0, spd, foc, zm, delay, hi, cap, _ in panels:
        l2 = loc - delay
        if l2 < 0: continue
        tile = A.cover(A.gfrac(s0 + l2 * spd), px(w), px(h), foc, zm * (1.08 - 0.08 * Z.ease(l2 / 14)))
        X, Y = int(px(x)), int(px(y)); ww = tile.shape[1]
        vis = int(round(ww * Z.ease(l2 / 7)))
        if vis > 0:
            if delay == 0: img[Y:Y + tile.shape[0], X:X + vis] = tile[:, :vis]
            else: img[Y:Y + tile.shape[0], X + ww - vis:X + ww] = tile[:, ww - vis:]
        a = Z.ease((l2 - 5) / 8)
        L.text(hi, P(x, y + h + 105), 76, 'TiroDevanagariHindi-Regular.ttf', Z.VERM, a, 'ls')
        L.text(cap, P(x + 230, y + h + 96), 52, 'InstrumentSerif-Italic.ttf', Z.INK, a, 'ls')
    # the line that joins the two wakes, drawn on the third beat
    d = Z.ease((n - B(20)) / 10)
    if d > 0:
        a_ = np.array(P(1370, 850)); b_ = np.array(P(2250, 1560))
        L.polyline(Z.partial([a_, b_], d), Z.VERM, 4, 1, dash=(26, 16)); L.circle(a_, px(34), Z.VERM, 4, d)
        if d > 0.95: L.circle(b_, px(34), Z.VERM, 4, 1)
    return Z.over(img, L.rgba)

# ------------------------------------------------------------------ phrase D: white to white
@functools.lru_cache(maxsize=1)
def noise_base():
    rng = np.random.default_rng(3)
    a = cv2.resize(rng.standard_normal((9, 16)).astype(np.float32), (Z.W, Z.H), interpolation=cv2.INTER_CUBIC)
    b = cv2.resize(rng.standard_normal((36, 64)).astype(np.float32), (Z.W, Z.H), interpolation=cv2.INTER_CUBIC)
    nz = a + 0.45 * b; nz = (nz - nz.min()) / (nz.max() - nz.min())
    gy, gx = np.gradient(cv2.GaussianBlur(nz, (0, 0), px(30)))
    return nz, gx / (np.abs(gx).max() + 1e-6), gy / (np.abs(gy).max() + 1e-6)

def white_morph(n):
    """spray white-out of the wake → dust white-out of the car. Noise-threshold dissolve with liquid displacement."""
    loc = n - B(27); N = B(28) + 9 - B(27); p = Z.ease(loc / N)
    a_img = Z.grade(Z.retimed(min(722 + loc * 0.9, 739), 1.0), exposure=0.1)
    b_img = Z.grade(Z.retimed(760 + loc * 0.65, 1.0), exposure=0.05)
    nz, gx, gy = noise_base(); amp = px(140) * math.sin(math.pi * p)
    yy, xx = np.mgrid[0:Z.H, 0:Z.W].astype(np.float32)
    wa = cv2.remap(a_img, xx + gx * amp, yy + gy * amp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(b_img, xx - gx * amp, yy - gy * amp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    m = np.clip((p * 1.4 - nz) / 0.25 + 0.5, 0, 1)[..., None]
    out = wa * (1 - m) + wb * m
    bloom = math.sin(math.pi * p) * 0.10
    return out + (np.asarray(Z.PAPER) - out) * bloom

# ------------------------------------------------------------------ phrase E: the floor (turf notation)
def turf_fx(img, loc, n, clip):
    pos, _ = clip.ramp.at(loc); H = Hat('S15', pos); L = Z.Layer(); d = Z.ease(loc / 14)
    c0 = np.array(TR['car_S15']['930'])                         # centre stage, ref plane (frame 930)
    t = np.linspace(0, 2 * math.pi * d, 200)
    ell = np.stack([c0[0] + 340 * np.cos(t - 1.2), c0[1] + 120 * np.sin(t - 1.2)], 1)
    L.polyline(proj(H, ell), Z.PAPER, 4, 0.95, dash=(30, 18))
    for j in range(8):    # eight count marks chalked around the circle
        a = Z.ease((loc - 6 - j * 2.2) / 4)
        if a <= 0: continue
        tj = -1.2 + j * 2 * math.pi / 8
        p_in = np.array([c0[0] + 300 * math.cos(tj), c0[1] + 106 * math.sin(tj)]); p_out = np.array([c0[0] + 380 * math.cos(tj), c0[1] + 134 * math.sin(tj)])
        q = proj(H, [p_in, p_out]); L.polyline(q, Z.PAPER, 4, a)
        lab = proj(H, [[c0[0] + 440 * math.cos(tj), c0[1] + 160 * math.sin(tj)]])[0]
        mono(L, str(j + 1), lab, 34, Z.PAPER, a, 'mm')
    # dotted path of the car, anchored to the turf
    f_hist = [f for f in range(915, int(pos) + 1)]
    if len(f_hist) > 1:
        ref_pts = [cv2.perspectiveTransform(np.float32([[TR['car_S15'][str(f)]]]), np.linalg.inv(Hat('S15', f)))[0, 0] for f in f_hist]
        L.polyline(proj(H, ref_pts), Z.VERM, 5, 0.95, dash=(14, 12))
    mono(L, 'CENTRE STAGE', proj(H, [[c0[0], c0[1] + 190]])[0], 30, Z.PAPER, d * 0.9, 'mm')
    L.text('the floor', P(160, 215), 64, 'InstrumentSerif-Italic.ttf', Z.PAPER, Z.ease((loc - 4) / 10), 'ls')
    return Z.over(img, L.rgba)

# ------------------------------------------------------------------ phrase F: the circuit (ground trail)
def circuit_fx(img, loc, n, clip):
    pos, _ = clip.ramp.at(loc)
    if pos < 1031 or pos > 1098: return img
    H = Hat('S17', pos); L = Z.Layer(); hist = list(range(max(1030, int(pos) - 34), int(pos) + 1))
    ref = [cv2.perspectiveTransform(np.float32([[TR['car_S17'][str(f)]]]), np.linalg.inv(Hat('S17', f)))[0, 0] for f in hist]
    q = proj(H, ref)
    fade = 1 - Z.ease((pos - 1090) / 8)
    # older half of the trail fades out
    L.polyline(q, Z.VERM, 5, 0.9 * fade, dash=(14, 11))
    # beat dots: source frames at which a beat happened during this clip
    for k in range(41, 47):
        fb = B(k)
        if fb < clip.f0 or fb > n: continue
        sp = clip.ramp.at(fb - clip.f0)[0]
        if sp < hist[0]: continue
        p_ref = cv2.perspectiveTransform(np.float32([[TR['car_S17'][str(int(sp))]]]), np.linalg.inv(Hat('S17', int(sp))))[0, 0]
        pq = proj(H, [p_ref])[0]
        L.circle(pq, px(16), Z.VERM, 4, fade, fill=True)
        mono(L, f'{k - 40}', pq + np.array([px(40), -px(30)]), 32, Z.PAPER, fade, 'ls')
    return Z.over(img, L.rgba)

# ------------------------------------------------------------------ phrase G: the stage (title behind skyline)
@functools.lru_cache(maxsize=8)
def skymatte(f):
    m = cv2.imread(f'{R}/cache/skymatte/m{int(f):05d}.png', cv2.IMREAD_GRAYSCALE)
    return cv2.resize(m, (Z.W, Z.H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255

def skyline_fx(img, loc, n, clip):
    pos, _ = clip.ramp.at(loc); f = int(round(pos))
    t0 = B(52); u = Z.ease((n - t0) / 30)
    if n < t0 - 2: return img
    T = SKY_T[min(max(f, 1176), 1279)]
    # title anchored in ref-1240 skyline space (1080 px): centred above the skyline at x 960, baseline y 470
    base = np.array([[960, 472 + 150 * (1 - u)]], np.float32)
    q = cv2.transform(base[None], T[:2])[0][0] * K
    scale = math.sqrt(abs(np.linalg.det(T[:2, :2])))
    t = Z.text_rgba('ज़िंदगी', int(round(560 * scale)), 'TiroDevanagariHindi-Regular.ttf', tuple(Z.PAPER))
    lay = np.zeros((Z.H, Z.W, 4), np.float32)
    Z.place(lay, t, (q[0], q[1]), 'ms', 1.0)
    m = skymatte(f)[..., None]
    lay[..., 3:4] *= m * 0.93
    # atmospheric integration: tint toward the local sky colour, soften slightly
    lay[..., :3] = lay[..., :3] * 0.86 + img * 0.14
    out = Z.over(img, lay)
    L = Z.Layer(); a = Z.ease((n - t0 - 16) / 12)
    L.text('zindagi — life, as a dance', (q[0], q[1] - px(520) * scale), 56, 'InstrumentSerif-Italic.ttf', Z.PAPER, a * 0.95, 'ms')
    return Z.over(out, L.rgba)

# ------------------------------------------------------------------ end card
END = fr(Z.MUSIC_END)
def end_card(n):
    loc = n - END
    img = Z.solid(Z.PAPER) * A.paper_tooth(); L = Z.Layer()
    cx = Z.W / 2
    L.text('ज़िंदगी', (cx, P(0, 1130)[1]), 300, 'TiroDevanagariHindi-Regular.ttf', Z.INK, 1, 'ms')
    L.text('a choreography for machines, water & air', (cx, P(0, 1290)[1]), 72, 'InstrumentSerif-Italic.ttf', Z.INK, Z.ease((loc - 6) / 10), 'ms')
    d = Z.ease((loc - 2) / 22)
    L.polyline(Z.partial([P(760, 1400), P(3080, 1400)], d), Z.INK, 2.2, 0.85)
    if d > 0.98: L.circle(P(3080, 1400), px(12), Z.VERM, 4, 1, fill=True)
    mono(L, 'MIAMI  ·  MUSIC: “ZINDAGI MERI DANCE DANCE”', (cx, P(0, 1500)[1]), 28, Z.INK, Z.ease((loc - 14) / 10) * 0.75, 'ms')
    out = Z.over(img, L.rgba)
    tail = Z.ease((loc - (TAIL_END - END - 10)) / 10)
    return out * (1 - tail) + Z.INK * tail
TAIL_END = END + 50

# ------------------------------------------------------------------ shot list
def fxw(f):  # adapt fx(img, loc, n, clip) to Clip's fx(img, loc, n)
    holder = {}
    def g(img, loc, n): return f(img, loc, n, holder['c'])
    return g, holder

def mk(f0, f1, s0, keys, fx=None, **kw):
    if fx is None: return Clip(f0, f1, s0, keys, **kw)
    g, h = fxw(fx); c = Clip(f0, f1, s0, keys, fx=g, **kw); h['c'] = c; return c

SHOTS = [
    mk(B(8), B(10), 141, [(0, 0.7), (27, 0.7)]),                                   # S03 tyre smoke (slow)
    mk(B(10), B(13), 176, [(0, 1.0), (41, 0.85)], fx=wheel_fx),                    # S04 doughnut + tracked ellipse
    ('ring', B(13), B(13) + 16),                                                   # ring wipe → spiral
    SPIRAL,                                                                        # S08 tour
    mk(B(16), B(18), 466, [(0, 1.6), (27, 1.6)]),                                  # S10 marsh, low and fast
    ('duet', B(18), B(22)),                                                        # paper duet
    mk(B(22), B(24), 586, [(0, 1.0), (27, 1.0)]),                                  # S12a rope from above
    mk(B(24), B(26), 645, [(0, 1.0), (27, 1.0)]),                                  # S12b rider
    mk(B(26), B(27), 676, [(0, 1.3), (14, 3.0)]),                                  # push into spray
    ('white', B(27), B(28) + 9),                                                   # white → white
    mk(B(28) + 9, B(32), 773, [(0, 0.45), (12, 0.55), (26, 1.5), (45, 1.3)]),       # S14 car out of the dust
    mk(B(32), B(36), 832, [(0, 1.25), (54, 1.2)]),                                 # S15 stadium dive
    mk(B(36), B(40), 914, [(0, 0.57), (54, 0.57)], fx=turf_fx),                    # S15 the floor
    mk(B(40), B(42), 948, [(0, 1.0), (10, 1.7), (28, 1.0)]),                       # S16 orange whip
    mk(B(42), B(46), 1026, [(0, 1.3), (54, 1.3)], fx=circuit_fx),                  # S17 circuit trail
    mk(B(46), B(48), 1097, [(0, 0.6), (27, 0.6)]),                                 # S17 hero close (slow)
    mk(B(48), B(50), 1118, [(0, 1.0), (16, 1.4), (27, 2.4)]),                      # S18a road → whip
    mk(B(50), END, 1185, [(0, 0.95), (82, 0.85)], fx=skyline_fx),                  # S18b the stage
    ('end', END, TAIL_END),
]

def frame(n):
    for s in SHOTS:
        if isinstance(s, tuple):
            kind, f0, f1 = s
            if f0 <= n < f1:
                if kind == 'ring': return Z.finish(ring_wipe(n), n)
                if kind == 'duet': return Z.finish(duet(n), n, grain=0.008, halation=0.03, vignette=False)
                if kind == 'white': return Z.finish(white_morph(n), n)
                if kind == 'end': return Z.finish(end_card(n), n, grain=0.008, halation=0, vignette=False)
        elif s.f0 <= n < s.f1 and not (s is SPIRAL and n < B(13) + 16):
            return Z.finish(s.render(n), n)
    raise ValueError(n)

if __name__ == '__main__':
    for s in SHOTS:
        if not isinstance(s, tuple): print(s.f0, s.f1, [round(float(x), 1) for x in s.src_range()])
        else: print(s)
