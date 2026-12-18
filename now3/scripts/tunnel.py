"""NOW IS A SURFACE V3: 'inside every image is another time'.
A stack of worlds, each living inside the previous one at the point its camera travels toward (tracked through the
footage's own optical flow), occluded by nearer things (monocular depth). Travel P (in levels) is integrated from the
song's low end: the bass moves us through the film. Every world keeps playing while it is visible.
render(P, n): j = floor(P) is the world we are in, u = frac(P) how far we have travelled toward the next one."""
import numpy as np, cv2, math, functools, sys
sys.path.insert(0, '/home/user/video-editing/now2/scripts'); import core as C, look as L
W, H = 1920, 1080; C0 = np.array([960.0, 540.0])
# ------------------------------------------------------------- anchors tracked through optical flow
def _flow_at(F, k, p):
    x, y = np.clip(p[0] / 2, 0, 958), np.clip(p[1] / 2, 0, 538); x0, y0 = int(x), int(y); fx, fy = x - x0, y - y0
    f = F[k, y0:y0 + 2, x0:x0 + 2].astype(np.float32)
    return (f[0, 0] * (1 - fx) + f[0, 1] * fx) * (1 - fy) + (f[1, 0] * (1 - fx) + f[1, 1] * fx) * fy
@functools.lru_cache(maxsize=None)
def track(name, t0, px, py):
    F = C.FL(name); T = F.shape[0] + 1; P = np.zeros((T, 2)); P[t0] = (px, py)
    for k in range(t0, T - 1): P[k + 1] = P[k] + _flow_at(F, k, P[k])
    for k in range(t0, 0, -1): P[k - 1] = P[k] - _flow_at(F, k - 1, P[k])
    from scipy.ndimage import gaussian_filter1d
    return np.stack([gaussian_filter1d(P[:, 0], 2), gaussian_filter1d(P[:, 1], 2)], 1)
def anchor_track(name, t0, p0):
    tr = track(name, t0, float(p0[0]), float(p0[1]))
    return lambda t: np.array([np.interp(t, np.arange(len(tr)), tr[:, 0]), np.interp(t, np.arange(len(tr)), tr[:, 1])])
def car_anchor(name):
    m = C.MAT(name); c = []
    for k in range(len(m)):
        a = m[k] > 128; ys, xs = np.nonzero(a); c.append((xs.mean() * 2, ys.mean() * 2) if len(xs) > 20 else (np.nan, np.nan))
    c = np.array(c); idx = np.arange(len(c)); ok = np.isfinite(c[:, 0])
    c = np.stack([np.interp(idx, idx[ok], c[ok, 0]), np.interp(idx, idx[ok], c[ok, 1])], 1)
    from scipy.ndimage import gaussian_filter1d
    c = np.stack([gaussian_filter1d(c[:, 0], 1.5), gaussian_filter1d(c[:, 1], 1.5)], 1)
    return lambda t: np.array([np.interp(t, idx, c[:, 0]), np.interp(t, idx, c[:, 1])])
def car_size(name, t):
    a = cv2.resize(C.matte(name, t), (960, 540)) > 0.5; ys, xs = np.nonzero(a)
    return (np.ptp(xs) + np.ptp(ys)) if len(xs) > 20 else 100.0
# ------------------------------------------------------------- the worlds
def pingpong(a, b, rate, off=0.0):
    def f(n):
        L_ = b - a; x = (off + n * rate) % (2 * L_); return a + (x if x < L_ else 2 * L_ - x)
    return f
class World:
    def __init__(s, name, tfun, anchor, scale, rot=0.0, mode='far', tint=(1, 1, 1), far_band=(0.45, 0.7), subj=None):
        s.subj = subj; s.ref_t = None; s.name, s.t, s.anchor, s.scale, s.rot, s.mode, s.tint, s.band = name, tfun, anchor, scale, rot, mode, np.array(tint, np.float32), far_band
    def image(s, n):
        return C.tsample(s.name, s.t(n)) * s.tint
    def far(s, n):
        d = C.depth(s.name, s.t(n), 14); lo, hi = np.quantile(d, s.band[0]), np.quantile(d, s.band[1])
        return np.clip((hi - d) / max(hi - lo, 1e-3), 0, 1)        # 1 = far
def aff_scale(Z, v):            # screen = (x - v) * Z + C0
    return np.array([[Z, 0, C0[0] - Z * v[0]], [0, Z, C0[1] - Z * v[1]]], np.float64)
def aff_nest(c, s, rot):        # parent = R(rot) (x - C0) * s + c
    ca, sa = math.cos(rot) * s, math.sin(rot) * s
    return np.array([[ca, -sa, c[0] - ca * C0[0] + sa * C0[1]], [sa, ca, c[1] - sa * C0[0] - ca * C0[1]]], np.float64)
def compose(A, B):              # A after B (2x3 affines)
    A3 = np.vstack([A, [0, 0, 1]]); B3 = np.vstack([B, [0, 0, 1]]); return (A3 @ B3)[:2]
def warp(img, A, interp=cv2.INTER_CUBIC):
    """outside the real footprint: a heavily blurred extension of the image itself (never a mirror, never a smear)"""
    w = cv2.warpAffine(img, A.astype(np.float32), (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT_101)
    f = cv2.warpAffine(np.ones(img.shape[:2], np.float32), A.astype(np.float32), (W, H), flags=cv2.INTER_LINEAR)
    if f.min() > 0.999: return w
    f = cv2.GaussianBlur(cv2.erode(f, np.ones((9, 9), np.uint8)), (0, 0), 6)
    b = cv2.GaussianBlur(cv2.resize(w, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 6); b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    if w.ndim == 3: f = f[..., None]
    return w * f + b * (1 - f)
def ellipse_mask(A, feather=0.35):
    """the nested frame's footprint on screen, as a soft ellipse inscribed in it"""
    Ai = cv2.invertAffineTransform(A.astype(np.float32)); X = Ai[0, 0] * C.XX + Ai[0, 1] * C.YY + Ai[0, 2]; Y = Ai[1, 0] * C.XX + Ai[1, 1] * C.YY + Ai[1, 2]
    r = np.sqrt(((X - C0[0]) / C0[0]) ** 2 + ((Y - C0[1]) / C0[1]) ** 2)
    return np.clip((1 - r) / feather, 0, 1).astype(np.float32)
def clamp_anchor(c, s):
    return np.array([np.clip(c[0], s * C0[0] + 8, W - s * C0[0] - 8), np.clip(c[1], s * C0[1] + 8, H - s * C0[1] - 8)])
def car_angle(name, t):
    a = (cv2.resize(C.matte(name, t), (960, 540)) > 0.5).astype(np.uint8); m = cv2.moments(a)
    if m['m00'] < 20: return 0.0
    return 0.5 * math.atan2(2 * m['mu11'], m['mu20'] - m['mu02'])
def rot2(a): return np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
def align(parent, child, n, ue, ref=False):
    """A(ue): parent view that moves the parent's car onto the child's car pose; returns (A, A_child)"""
    tp, tc = (parent.ref_t, child.ref_t) if ref else (parent.t(n), child.t(n)); pp = parent.anchor(tp); pc = (child.subj or child.anchor)(tc)
    th = car_angle(parent.name, tp) - car_angle(child.name, tc); th = (th + math.pi / 2) % math.pi - math.pi / 2
    k = car_size(child.name, tc) / max(car_size(parent.name, tp), 1.0)
    M = rot2(-th * ue) * (k ** ue); tr = pp + (pc - pp) * ue
    A = np.c_[M, tr - M @ pp]
    Mi = rot2(th) / k; Ti = np.c_[Mi, pp - Mi @ pc]                 # child coords -> parent coords (inverse alignment)
    return A, compose(A, Ti)
def view(worlds, P, n):
    j = int(min(math.floor(P), len(worlds) - 2)); u = P - j; w = worlds[j]
    s = w.scale; c = clamp_anchor(w.anchor(w.t(n)), s) if w.mode != 'subject' else w.anchor(w.t(n)); Z = s ** (-u); ue = C.smooth(0, 1, u)
    v = C0 + (c - C0) * min(1.0, ue * 1.0)
    # exact arrival: at u=1 the view rect must equal the nested frame
    A = aff_scale(Z, v)
    return j, u, A, c
def render(worlds, P, n, depth=3, emerge=1.0):
    j, u, A, c = view(worlds, P, n); w = worlds[j]
    subj = w.mode == 'subject'
    if subj: A, Asub = align(w, worlds[j + 1], n, C.smooth(0, 1, u))
    img = warp(w.image(n), A)
    parentA = A; parent = w
    for lvl in range(1, depth + 1):
        if j + lvl >= len(worlds): break
        child = worlds[j + lvl]; pc = parent.anchor(parent.t(n)); pc = clamp_anchor(pc, parent.scale) if parent.mode != 'subject' else pc
        rot = parent.rot
        if parent.mode == 'subject':
            if lvl == 1: Ac = Asub
            else: _, Ts = align(parent, child, n, 0.0, ref=True); Ac = compose(parentA, compose(cv2.invertAffineTransform(parentA.astype(np.float32)).astype(np.float64), Ts)) if False else compose(parentA, Ts)
        else:
            Ac = compose(parentA, aff_nest(pc, parent.scale, rot))
        size = abs(Ac[0, 0]) * W
        if size < 18: break
        cim = warp(child.image(n), Ac); foot = warp(np.ones((H, W), np.float32), Ac, cv2.INTER_LINEAR)
        if parent.mode == 'subject':
            uu = u if lvl == 1 else 0.0
            car = cv2.GaussianBlur(warp(C.matte(parent.name, parent.t(n)), parentA, cv2.INTER_LINEAR), (0, 0), 2)
            sp = parentA @ np.r_[parent.anchor(parent.ref_t if lvl > 1 else parent.t(n)), 1]; d = np.sqrt((C.XX - sp[0]) ** 2 + (C.YY - sp[1]) ** 2)
            sc = math.hypot(parentA[0, 0], parentA[0, 1])
            R = (0.1 + 1.6 * C.smooth(0.05, 0.85, uu)) * W * sc
            m = np.clip((R - d) / (0.25 * W * sc), 0, 1) * (ellipse_mask(parentA, 0.2) if lvl > 1 else 1.0) * (1 - car * (1 - C.smooth(0.9, 0.98, uu)))
        else:
            far = warp(parent.far(n), parentA, cv2.INTER_LINEAR)
            uu = u if lvl == 1 else 0.0
            occl = far + (1 - far) * C.smooth(0.86, 0.99, uu)
            m = ellipse_mask(Ac, 0.35 if uu < 0.9 else 0.35 * (1 - C.smooth(0.9, 1.0, uu)) + 1e-3) * occl
            if uu > 0.85: m = np.maximum(m, C.smooth(0.85, 0.97, uu))
        m = m * np.clip(cv2.erode(foot, np.ones((5, 5), np.uint8)), 0, 1)
        if j == 0: m = m * emerge
        img = img * (1 - m[..., None]) + cim * m[..., None]
        parentA = Ac; parent = child
    return img
