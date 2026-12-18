"""ZINDAGI — section A: pre-roll, seven stabs (notebook page), count-in freezes 5-6-7-8, release on ONE.
Film frames 0 .. fr(DROP)+ (drop handled in film_b)."""
import numpy as np, cv2, functools, math
import zcore as Z
from zcore import px, fr

S = Z.SCALE
def P(x, y): return (x * S, y * S)          # design coords (3840 space) -> render px

F_STAB = [fr(t) for t in Z.STABS]           # 27,43,54,69,82,95,109
F_CNT = [fr(t) for t in Z.COUNTS]           # 125,152,178,205
F_DROP = fr(Z.DROP)                         # 231

@functools.lru_cache(maxsize=24 if Z.SCALE <= 0.5 else 6)
def graded(i, sat=0.86, exposure=0.0):
    return Z.grade(Z.src(i), sat=sat, exposure=exposure)

# ---------- page header (paper notebook) ----------
def header(L, a=1.0):
    L.text('ज़िंदगी', P(160, 205), 92, 'TiroDevanagariHindi-Regular.ttf', Z.INK, a, 'ls')
    L.text('a choreography for machines, water & air', P(520, 200), 64, 'InstrumentSerif-Italic.ttf', Z.INK, a, 'ls')
    L.text('MIAMI  25°46′N  80°11′W', P(3680, 196), 30, 'DMMono-Regular.ttf', Z.INK, a * 0.8, 'rs', tracking=4)
    L.polyline([P(160, 232), P(3680, 232)], Z.INK, 2.2, a * 0.85)

# ---------- seven stab windows ----------
# (x, y, w, h) design px, source start frame, focus (fx, fy) in source, zoom, caption
WIN = [   # (rect), src start, focus, zoom, numeral, caption, speed
    ((160, 300, 1100, 680),  138, (0.45, 0.55), 1.00, 'i',   'pirouette', 0.36),
    ((1340, 300, 760, 680),  526, (0.40, 0.62), 1.25, 'ii',  'glissade', 0.55),
    ((2180, 300, 720, 680),  312, (0.55, 0.62), 1.00, 'iii', 'tour', 0.85),
    ((2980, 300, 700, 1600),  52, (0.50, 0.50), 1.00, 'iv',  'pas de deux', 0.40),
    ((160, 1060, 740, 840),  786, (0.62, 0.45), 1.15, 'v',   'jeté', 0.95),
    ((980, 1060, 1120, 840), 898, (0.40, 0.55), 1.00, 'vi',  'promenade', 1.0),
    ((2180, 1060, 720, 840), 1200, (0.50, 0.45), 1.00, 'vii', 'the stage', 1.0),
]
def gfrac(fi):
    """fractional source frame, UNGRADED (tiles are graded after cropping: same result, far cheaper at 4K)."""
    i0 = int(np.floor(fi)); a = fi - i0
    A = Z._load(i0)
    return A if a < 0.05 else A * (1 - a) + Z._load(i0 + 1) * a

def cover(img, w, h, focus, zoom):
    """crop source to aspect w:h around focus with zoom, resize to (w,h) px."""
    Hs, Ws = img.shape[:2]; ar = w / h
    cw = min(Ws, Hs * ar) / zoom; ch = cw / ar
    cx = np.clip(focus[0] * Ws, cw / 2, Ws - cw / 2); cy = np.clip(focus[1] * Hs, ch / 2, Hs - ch / 2)
    x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
    return cv2.resize(img[y0:y0 + int(ch), x0:x0 + int(cw)], (int(w), int(h)), interpolation=cv2.INTER_AREA)

def page(n):
    img = Z.solid(Z.PAPER)
    # paper tooth: very low-frequency mottling (static)
    img *= paper_tooth()
    L = Z.Layer()
    head_a = Z.ease((n - 4) / 14)
    header(L, head_a)
    for k, ((x, y, w, h), s0, foc, zm, num, cap, spd) in enumerate(WIN):
        fs = F_STAB[k]
        if n < fs: continue
        loc = n - fs
        rev = Z.ease(loc / 5.0)                     # vertical wipe reveal, 5 frames
        tile = Z.grade(cover(gfrac(s0 + loc * spd), px(w), px(h), foc, zm * (1.06 - 0.06 * Z.ease(loc / 10))))
        X, Y = int(px(x)), int(px(y)); hh = tile.shape[0]
        vis = int(round(hh * rev))
        if vis > 0:
            img[Y + hh - vis:Y + hh, X:X + tile.shape[1]] = tile[hh - vis:]
        a = Z.ease((loc - 3) / 6)
        L.text(num, P(x, y + h + 62), 34, 'InstrumentSerif-Italic.ttf', Z.VERM, a, 'ls')
        L.text(cap.upper(), P(x + 90, y + h + 58), 26, 'DMMono-Regular.ttf', Z.INK, a * 0.85, 'ls', tracking=5)
        L.text(f'{k + 1:02d}/07', P(x + w, y + h + 58), 26, 'DMMono-Regular.ttf', Z.INK, a * 0.55, 'rs', tracking=3)
    return Z.over(img, L.rgba)

@functools.lru_cache(maxsize=1)
def paper_tooth():
    rng = np.random.default_rng(7)
    a = cv2.resize(rng.standard_normal((27, 48)).astype(np.float32), (Z.W, Z.H), interpolation=cv2.INTER_CUBIC)
    b = cv2.resize(rng.standard_normal((270, 480)).astype(np.float32), (Z.W, Z.H), interpolation=cv2.INTER_CUBIC)
    return (1 + 0.0045 * a + 0.0035 * b)[..., None]

def opening(n):
    """0..F_STAB[0]: paper, header writes in, a single floor line draws across."""
    img = Z.solid(Z.PAPER) * paper_tooth(); L = Z.Layer()
    header(L, Z.ease((n - 4) / 14))
    return Z.over(img, L.rgba)

# ---------- count-in freezes ----------
FREEZE = {
    0: dict(f=184, num='५', word='FIVE',  term='pirouette — the rear wheel turns in place', npos=(3420, 1930), nanchor='rs'),
    1: dict(f=540, num='६', word='SIX',   term='pas de deux — rider and car share one line', npos=(3420, 1930), nanchor='rs'),
    2: dict(f=330, num='७', word='SEVEN', term='tour — a spiral descending seven floors', npos=(3420, 1930), nanchor='rs'),
    3: dict(f=64,  num='८', word='EIGHT', term='hold — release on one', npos=(420, 1930), nanchor='ls'),
}
CENT = {184: (2090, 788), 540: (1453, 1129), 64: (1991, 829)}

@functools.lru_cache(maxsize=4)
def mask(f):
    m = cv2.imread(f'{Z.ROOT}/assets/roto/mask_f{f:05d}.png', cv2.IMREAD_GRAYSCALE)
    return (cv2.resize(m, (Z.W, Z.H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]

def notation(k, loc, L):
    d = Z.ease(loc / 12)          # draw-on progress
    if k == 0:   # rear wheel pirouette
        c = np.array(P(985, 945)); r = px(330)
        ang = np.linspace(math.radians(200), math.radians(200 + 320 * d), 90)
        pts = np.stack([c[0] + r * np.cos(ang), c[1] + r * 0.55 * np.sin(ang)], 1)
        L.polyline(pts, Z.VERM, 4, 1, dash=(26, 16))
        if d > 0.2: L.arrow(pts[-1], pts[-1] - pts[-3], 30, Z.VERM, 4)
        L.cross(c, 30, Z.VERM, 3, d)
        L.text('360°', (c[0] - px(40), c[1] + px(430)), 34, 'DMMono-Regular.ttf', Z.PAPER, d, 'ls', tracking=4)
    if k == 1:   # rider <-> car on the levee
        a = np.array(P(1453, 1080)); b = np.array(P(2945, 420))
        seg = Z.partial([a, b], d)
        L.polyline(seg, Z.VERM, 4, 1, dash=(22, 16))
        L.circle(a, px(120), Z.VERM, 4, d); L.circle(b, px(70), Z.VERM, 4, Z.ease((loc - 8) / 6))
        L.text('A', (a[0] - px(170), a[1] - px(100)), 40, 'InstrumentSerif-Italic.ttf', Z.PAPER, d, 'ls')
        L.text('B', (b[0] + px(95), b[1] - px(40)), 40, 'InstrumentSerif-Italic.ttf', Z.PAPER, Z.ease((loc - 8) / 6), 'ls')
    if k == 2:   # spiral
        c = np.array(P(2425, 1375)); s_ = np.linspace(0, d, 300)
        th = math.radians(222) - 2.25 * math.pi * (1 - s_)
        rr = px(170) + px(920) * s_
        pts = np.stack([c[0] + rr * np.cos(th), c[1] + rr * np.sin(th)], 1)
        L.polyline(pts, Z.VERM, 4, 1, dash=(24, 16)); L.cross(c, 30, Z.VERM, 3, d)
        if d > 0.2: L.arrow(pts[-1], pts[-1] - pts[-3], 30, Z.VERM, 4)
        if d > 0.95: L.circle(P(1620, 640), px(90), Z.VERM, 4, Z.ease((loc - 12) / 4))
    if k == 3:   # forward release path
        c = np.array(P(1991, 829)); path = np.array([c, c + np.array(P(380, 420)), c + np.array(P(1150, 1050))])
        t_ = np.linspace(0, 1, 60); bez = ((1 - t_) ** 2)[:, None] * path[0] + (2 * (1 - t_) * t_)[:, None] * path[1] + (t_ ** 2)[:, None] * path[2]
        seg = Z.partial(bez, d); L.polyline(seg, Z.VERM, 4, 1, dash=(26, 16))
        if d > 0.2: L.arrow(seg[-1], seg[-1] - seg[-3], 32, Z.VERM, 4)
        L.cross(c, 30, Z.VERM, 3, d)

def freeze(n):
    k = max(i for i in range(4) if n >= F_CNT[i]); loc = n - F_CNT[k]
    D = FREEZE[k]; f = D['f']; dur = (F_CNT[k + 1] if k < 3 else F_DROP) - F_CNT[k]
    u = loc / dur
    base = graded(f)
    if f in CENT:
        cx, cy = P(*CENT[f])
        bg = Z.affine(base, 1.0 + 0.035 * u, 0, cx, cy)
        fg = Z.affine(base, 1.0 + 0.075 * u, 0, cx, cy); m = Z.affine(mask(f)[..., 0], 1.0 + 0.075 * u, 0, cx, cy)[..., None]
        img = bg * (1 - m) + fg * m
    else:   # spiral: slow rotation push about the well
        cx, cy = P(2425, 1375); img = Z.affine(base, 1.0 + 0.05 * u, -6 * u, cx, cy)
    L = Z.Layer()
    notation(k, loc, L)
    if f in CENT: L.rgba = Z.affine(L.rgba, 1.0 + 0.075 * u, 0, cx, cy, border=cv2.BORDER_CONSTANT)
    else: L.rgba = Z.affine(L.rgba, 1.0 + 0.05 * u, -6 * u, cx, cy, border=cv2.BORDER_CONSTANT)
    a = Z.ease(loc / 4)
    X, Y = P(*D['npos'])
    L.text(D['num'], (X, Y + px(40) * (1 - a)), 760, 'TiroDevanagariHindi-Regular.ttf', Z.PAPER, 0.94 * a, D['nanchor'])
    tx = X if D['nanchor'] == 'ls' else X
    L.text(f"0{5 + k} / 08   {D['word']}", P(3680, 200), 34, 'DMMono-Regular.ttf', Z.PAPER, a * 0.95, 'rs', tracking=6)
    L.text(D['term'], P(160, 210), 60, 'InstrumentSerif-Italic.ttf', Z.PAPER, Z.ease((loc - 3) / 8) * 0.95, 'ls')
    return Z.over(img, L.rgba)

def frame(n):
    if n < F_STAB[0]:
        out = opening(n); return Z.finish(out, n, grain=0.008, halation=0, vignette=False)
    if n < F_CNT[0]:
        return Z.finish(page(n), n, grain=0.008, halation=0.03, vignette=False)
    if n < F_DROP:
        return Z.finish(freeze(n), n)
    raise ValueError(n)
