"""NATIVE RESOLUTION prototype: each subject is recorded in its own format, as a property of its body.
The rider: Super 8 (18 fps cadence, gate weave, reversal-film colour, grain, halation). The car: 1996 Hi8 (interlaced
fields, smeared chroma, AGC breathing, a date stamp that travels with it). The world: clean digital. The rider loses
tape generations beat by beat; on the song's bass break everything becomes one silver print in silence; afterwards
an empty marsh still stutters at 18 fps. Song 2:07.96-2:32.0, the 2:23.45 break replaced by true silence.
Formats are emulated digitally; masks are per-frame GrabCut roto."""
import numpy as np, cv2, sys, math, functools
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
B = '/home/user/video-editing/should_not_exist/native_resolution/build'
N = 576
SEGS = [  # film a, b, src start, speed, layers
    (0, 108, 524, 0.46, [('rider_S11', 'super8'), ('car_S11', 'hi8')]),
    (108, 217, 176, 0.20, [('car_S04', 'hi8')]),
    (217, 326, 645, 0.41, [('rider_S12', 'gen')]),
    (326, 372, 548, 0.54, [('rider_S11', 'flick'), ('car_S11', 'flick')]),
    (372, 435, 560, 0.0, 'print'),
    (435, N, 466, 0.40, 'empty'),
]
@functools.lru_cache(maxsize=64)
def mask(name, f):
    m = cv2.imread(f'{B}/masks/{name}/f{int(f):05d}.png', cv2.IMREAD_GRAYSCALE)
    if m is None: return None
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.6)[..., None]
RANGE = {'rider_S11': (524, 573), 'car_S11': (524, 573), 'car_S04': (176, 198), 'rider_S12': (645, 690)}
def clean(im): return np.clip((im - 0.5) * 1.04 + 0.5, 0, 1)
def super8(im, key, strength=1.0):
    rng = np.random.default_rng(key)
    x = cv2.GaussianBlur(im, (0, 0), 1.3)
    x = np.clip((x - 0.5) * 1.3 + 0.52, 0, 1); x = x ** np.array([0.92, 1.0, 1.12]) * np.array([1.06, 1.0, 0.9])
    hsv = cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2HSV); hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 1); x = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
    hal = cv2.GaussianBlur(np.clip(x.mean(2) - 0.7, 0, 1), (0, 0), 8)[..., None] * np.array([0.9, 0.25, 0.1]); x = x + hal
    g = cv2.resize(rng.standard_normal((sx.H // 2, sx.W // 2)).astype(np.float32), (sx.W, sx.H))[..., None]
    x = x + g * 0.06 * strength; x = x * (1 + rng.uniform(-0.04, 0.04))
    M = np.float32([[1, 0, rng.uniform(-3, 3)], [0, 1, rng.uniform(-2, 2)]]); return np.clip(cv2.warpAffine(x, M, (sx.W, sx.H), borderMode=cv2.BORDER_REFLECT), 0, 1)
def hi8(cur, prev, n):
    rng = np.random.default_rng(n)
    small = cv2.resize(cur, (560, 360), interpolation=cv2.INTER_AREA); smallp = cv2.resize(prev, (560, 360), interpolation=cv2.INTER_AREA)
    fr = small.copy(); fr[1::2] = smallp[1::2]                     # two fields, captured 1/60 s apart
    ycc = cv2.cvtColor(fr, cv2.COLOR_RGB2YCrCb); ycc[..., 1:] = (np.roll(cv2.blur(ycc[..., 1:], (17, 1)), 5, axis=1) - 0.5) * 1.15 + 0.5
    fr = np.clip(cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB), 0, 1) * np.array([0.94, 1.0, 1.08]) + 0.03
    fr = fr * (1 + 0.06 * math.sin(n * 0.35)) + rng.standard_normal(fr.shape).astype(np.float32) * 0.03
    return np.clip(cv2.resize(fr, (sx.W, sx.H), interpolation=cv2.INTER_NEAREST if False else cv2.INTER_LINEAR), 0, 1)
def gen_loss(im, k, key):
    rng = np.random.default_rng(key); x = super8(im, key)
    if k > 0:
        x = cv2.GaussianBlur(x, (0, 0), 0.6 * k)
        ycc = cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2YCrCb); ycc[..., 1:] = np.roll(cv2.blur(ycc[..., 1:], (3 + 4 * k, 1)), 2 * k, axis=1); x = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB)
    if k >= 3:
        for _ in range(k - 2):
            y = int(rng.uniform(0, sx.H)); h = int(rng.uniform(2, 6)); x[y:y + h] = np.clip(x[y:y + h] + 0.6, 0, 1)
    if k >= 5: x = x * 0.85 + x.mean(2, keepdims=True) * 0.15 + np.array([0.06, -0.03, 0.05]) * (k - 4) * 0.5
    return np.clip(x, 0, 1)
def stamp_near(img, name, f, year='1996'):
    m = mask(name, f)
    if m is None: return img
    ys, xs = np.nonzero(m[..., 0] > 0.5)
    if not len(xs): return img
    t = sx.text_mask(f'MAR 14 {year}', 'GeistMono-Regular.ttf', 30); sx.stamp(img, t, xs.mean(), ys.min() - 30, (1.0, 0.6, 0.15), 1.0, 'mb'); return img
def layer_src(name, sf, cadence):
    a, b = RANGE[name]; return min(max(sf, a), b)
def frame(n):
    for a, b, s0, sp, L in SEGS:
        if not (a <= n < b): continue
        loc = n - a
        if L == 'print': return print_frame(n, loc)
        if L == 'empty':
            n18 = math.floor(loc * 18 / sx.FPS) * sx.FPS / 18; im = super8(sx.src(s0 + n18 * sp), int(n18 * 7) + 3, 0.8)
            fade = 1 - sx.ease((n - (N - 16)) / 14); return im * fade
        sf = s0 + loc * sp; base = sx.src(sf)
        for name, _ in L:   # each subject exists only in its own format: paint it out of the world layer
            mb = mask(name, round(layer_src(name, sf, 24)))
            if mb is None: continue
            hole = (cv2.dilate((mb[..., 0] > 0.2).astype(np.uint8), np.ones((31, 31), np.uint8)))
            small = cv2.resize((base * 255).astype(np.uint8), (960, 540)); hs = cv2.resize(hole, (960, 540), interpolation=cv2.INTER_NEAREST)
            fill = cv2.resize(cv2.inpaint(small, hs, 7, cv2.INPAINT_TELEA), (sx.W, sx.H)).astype(np.float32) / 255
            hb = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 3)[..., None]; base = base * (1 - hb) + fill * hb
        img = clean(base)
        for name, kind in L:
            if kind == 'flick': kind = ['super8', 'hi8', 'clean'][(n // 3 + (name == 'car_S11')) % 3]
            if kind in ('super8', 'gen'):
                n18 = math.floor(loc * 18 / sx.FPS) * sx.FPS / 18; f_ = layer_src(name, s0 + n18 * sp, 18)
                if kind == 'gen':
                    k = int(loc / 13.57)
                    lay = gen_loss(sx.src(f_), k, int(n18 * 13) + k)
                else: lay = super8(sx.src(f_), int(n18 * 13))
                m = mask(name, round(f_))
            elif kind == 'hi8':
                f_ = layer_src(name, sf, 30); lay = hi8(sx.src(f_), sx.src(max(RANGE[name][0], f_ - 0.5 * max(sp, 0.5))), n); m = mask(name, round(f_))
            else:
                f_ = layer_src(name, sf, 24); lay = img; m = mask(name, round(f_))
            if m is None: continue
            if name.startswith('car_S11') or name == 'car_S04': m = cv2.dilate(m[..., 0], np.ones((5, 5), np.float32))[..., None]
            if kind == 'gen': m = cv2.GaussianBlur(cv2.dilate(m[..., 0], np.ones((25, 25), np.float32)), (0, 0), 4)[..., None]
            img = img * (1 - m) + lay * m
            if kind == 'hi8' or (n >= 326 and name == 'car_S11'):
                yr = '1996' if n < 326 else str(1996 + int((n - 326) / 46 * 30))
                stamp_near(img, name, round(f_), yr)
        return np.clip(sx.grain(img, n, 0.012), 0, 1)
    return np.zeros((sx.H, sx.W, 3), np.float32)
@functools.lru_cache(maxsize=1)
def print_base():
    # one shared format: the duet frame (rider Super 8, car Hi8 before) printed as a single silver-gelatin photograph
    im = sx.src(560); g = im @ np.array([0.3, 0.59, 0.11], np.float32); g = np.clip((g - 0.45) * 1.25 + 0.5, 0, 1)
    rng = np.random.default_rng(42); g = g + cv2.resize(rng.standard_normal((540, 960)).astype(np.float32), (sx.W, sx.H)) * 0.035
    paper = np.array([0.93, 0.91, 0.86], np.float32); ink = np.array([0.06, 0.06, 0.07], np.float32)
    pic = ink + g[..., None] * (paper - ink)
    page = np.ones((sx.H + 160, sx.W + 160, 3), np.float32) * paper; page[80:80 + sx.H, 80:80 + sx.W] = pic
    yy, xx = np.mgrid[0:300, 0:240].astype(np.float32); r = np.sqrt(((xx - 120) / 1.0) ** 2 + ((yy - 150) / 1.25) ** 2)
    ridges = (0.5 + 0.5 * np.sin(r / 3.1 + 0.6 * np.sin(xx / 23) + 0.4 * np.cos(yy / 31))) * np.exp(-(r / 110) ** 4) * 0.045
    page[sx.H - 260:sx.H + 40, sx.W - 120:sx.W + 120] -= ridges[..., None]
    return np.clip(page, 0, 1)
def print_frame(n, loc):
    if loc < 2: return np.ones((sx.H, sx.W, 3), np.float32)        # the flash
    page = print_base(); s = 0.86 + 0.015 * loc / 63; ang = -1.2 + 0.4 * loc / 63
    M = cv2.getRotationMatrix2D(((sx.W + 160) / 2, (sx.H + 160) / 2), ang, s); M[0, 2] += -80 + 3 * math.sin(loc / 9); M[1, 2] += -80 + 2 * math.cos(loc / 11)
    out = cv2.warpAffine(page, M, (sx.W, sx.H), borderValue=(0.03, 0.03, 0.035))
    a = sx.ease((loc - 2) / 6); return np.clip(np.ones_like(out) * (1 - a) + out * a, 0, 1)
if __name__ == '__main__': sx.render(f'{B}/frames', range(N), frame)
