"""SEQUENCE D: TYPOGRAPHY BECOMES TIME.
ZINDAGI is carved into the reconstructed road along the car's real path. The trenches are made of time:
- walls: at depth z the wall shows that exact spot of road as it was z * KZ frames ago, so whatever crossed the edge
  of a letter (the car, its smoke, its shadow) is written into the wall as a streak that sinks as time passes;
- floor: the road as it was T_FLOOR frames ago, with time also flowing along the reading direction of the word;
- ground: the present.
The camera discovers the word: from directly above, down into a trench, along a stroke between walls of footage,
then out across the road at a grazing angle while the car drives through the letters."""
import numpy as np, cv2, math, functools
import core as C, look as L, r3, world as Wd
DZ = 230.0          # trench depth (world px)
KZ = 0.36           # frames of past per px of depth
T_FLOOR = DZ * KZ
LH = 300            # letter height in world px
@functools.lru_cache(maxsize=1)
def frame_axes():
    c, s = Wd.path(); k = 16
    tg = c[k + 6] - c[k - 6]; tg = tg / np.linalg.norm(tg); nm = np.array([-tg[1], tg[0]])
    return c[k] - nm * 30, tg, nm           # word centre (a little off the racing line), reading axis, up-the-page axis
@functools.lru_cache(maxsize=1)
def word():
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/Boldonse-Regular.ttf', 400)
    txt = 'ZINDAGI'; w = int(f.getlength(txt) + 60 * 7) + 200; h = 760
    im = Image.new('L', (w, h), 0); d = ImageDraw.Draw(im); x = 100
    for ch in txt: d.text((x, h / 2), ch, font=f, fill=255, anchor='lm'); x += f.getlength(ch) + 60
    a = np.asarray(im, np.float32) / 255; ys, xs = np.nonzero(a > 0.5)
    a = a[ys.min() - 4:ys.max() + 5, xs.min() - 4:xs.max() + 5]
    s = LH / a.shape[0]; a = cv2.resize(a, (int(a.shape[1] * s), LH), interpolation=cv2.INTER_AREA)
    return a                                    # word-local raster, 1 px = 1 world px, origin at its centre
def to_local(x, y):
    O, ex, ey = frame_axes(); a = word(); dx, dy = x - O[0], y - O[1]
    u = dx * ex[0] + dy * ex[1] + a.shape[1] / 2; v = (dx * ey[0] + dy * ey[1]) + a.shape[0] / 2
    return u, v
def to_world(u, v):
    O, ex, ey = frame_axes(); a = word(); uu = u - a.shape[1] / 2; vv = (v - a.shape[0] / 2)
    return O[0] + uu * ex[0] + vv * ey[0], O[1] + uu * ex[1] + vv * ey[1]
def inside(x, y):
    a = word(); u, v = to_local(x, y)
    return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
@functools.lru_cache(maxsize=1)
def contour(step=0.7):
    a = (word() > 0.5).astype(np.uint8); cs, _ = cv2.findContours(a, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    pts, nrm = [], []
    for c in cs:
        c = c[:, 0, :].astype(np.float32); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        u = np.arange(0, L_[-1], step); x = np.interp(u, L_, c[:, 0]); y = np.interp(u, L_, c[:, 1])
        tx = np.gradient(x); ty = np.gradient(y); nn = np.hypot(tx, ty) + 1e-9
        pts.append(np.stack([x, y], 1)); nrm.append(np.stack([ty / nn, -tx / nn], 1))
    return np.vstack(pts), np.vstack(nrm)
@functools.lru_cache(maxsize=1)
def floor_pts(step=0.8):
    a = word(); ys, xs = np.mgrid[0:a.shape[0]:step, 0:a.shape[1]:step]; m = cv2.remap(a, xs.astype(np.float32), ys.astype(np.float32), cv2.INTER_LINEAR) > 0.5
    u, v = xs[m].astype(np.float32), ys[m].astype(np.float32)
    dist = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5); de = remap_pts(dist, u, v)[:, 0]
    return u, v, de
def remap_pts(img, sx_, sy_):
    n = len(sx_); w = 2048; h = (n + w - 1) // w; pad = h * w - n
    mx = np.r_[sx_, np.zeros(pad, np.float32)].reshape(h, w); my = np.r_[sy_, np.zeros(pad, np.float32)].reshape(h, w)
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).reshape(h * w, -1)[:n]
def sample_ground(x, y, t):
    """colour of world ground points (x, y) in the chase at (fractional) source times t (per point)"""
    t = np.clip(t, 0, 91.999); k0 = np.floor(t).astype(np.int32); a = (t - k0).astype(np.float32); out = np.zeros((len(x), 3), np.float32)
    for k in np.unique(k0):
        for kk, wgt in ((k, None), (k + 1, True)):
            m = k0 == k; Hi = np.linalg.inv(Wd.Hs[min(kk, 92)]); q = np.stack([x[m], y[m], np.ones(m.sum())], 1) @ Hi.T
            sx_, sy_ = (q[:, 0] / q[:, 2]).astype(np.float32), (q[:, 1] / q[:, 2]).astype(np.float32)
            img = np.asarray(Wd.V[min(kk, 92)]); col = remap_pts(img, sx_, sy_).astype(np.float32) / 255
            out[m] += col * ((1 - a[m])[:, None] if wgt is None else a[m][:, None])
    return out
def geometry(present, lz=1.0):
    """wall + floor points of the carved word at a given source 'present' time. lz scales the depth (0 = flat)."""
    (cu, cv_), _ = contour(), None
    (cpt, cn) = contour(0.6); cu, cv_ = cpt[:, 0], cpt[:, 1]; wx, wy = to_world(cu, cv_)
    nx_, ny_ = to_world(cu + cn[:, 0], cv_ + cn[:, 1]); nx_, ny_ = nx_ - wx, ny_ - wy        # outward normal in world
    zz = np.arange(0.8, DZ, 0.8); nl = len(zz)
    X = np.tile(wx, nl); Y = np.tile(wy, nl); Z = (np.repeat(zz, len(wx)) * lz).astype(np.float32)
    zr = np.repeat(zz, len(wx))
    # the wall is the road beyond the edge folded down into the trench, and aged: depth z = z px outward, z*KZ frames ago
    sxw = X + np.tile(nx_, nl) * zr; syw = Y + np.tile(ny_, nl) * zr
    colw = sample_ground(sxw, syw, present - zr * KZ) * (0.8 + 0.2 * (1 - zr / DZ))[:, None]
    fu, fv, de = floor_pts(); fx, fy = to_world(fu, fv)
    tf = present - T_FLOOR - fu / word().shape[1] * 20 - de * 0.05
    colf = sample_ground(fx, fy, tf) * 0.8
    P = np.vstack([np.stack([X, Y, Z], 1), np.stack([fx, fy, np.full(len(fx), DZ * lz)], 1)]).astype(np.float32)
    return P, np.vstack([colw, colf]).astype(np.float32)
def occluders(r=180):
    """ground ring around the letters (for shadows into the trenches)"""
    a = word(); ring = cv2.dilate((a > 0.5).astype(np.uint8), np.ones((r, r), np.uint8)) - (a > 0.5)
    ys, xs = np.nonzero(ring[::3, ::3]); x, y = to_world(xs * 3.0, ys * 3.0); return np.stack([x, y, np.zeros(len(x))], 1).astype(np.float32)
def render(cam, present, live=True, lz=1.0, extra=None, sun_dir=(-0.80, 0.32, 0.50), amb=0.5, key=0.8):
    fr = r3.Frame(cam); P, col = geometry(present, lz)
    fr.add(P, col, sp=1.0, minfp=1.0, maxfp=48)
    if extra is not None: fr.add(*extra)
    Wd.ground(fr, live=(int(round(present)), 1.0) if live else None, hole=lambda x, y: inside(x, y) > 0.5)
    O = frame_axes()[0]; sun = r3.Light(sun_dir, center=np.r_[O, 0], extent=2600, res=2048).occluders(occluders()).occluders(P[::3])
    img = r3.shade(fr, sun, amb=amb, key=key, ao=0.35)
    return r3.atmosphere(img, fr), fr

N0, N1 = 908, 1127
def present(n): return 3.0 + (n - N0) * 0.36                     # the chase replays beneath the word
def W_(u, v, z):
    x, y = to_world(np.array([float(u)]), np.array([float(v)])); return np.array([x[0], y[0], z])
def camera(n):
    a = word(); O, ex, ey = frame_axes(); cu, cv = a.shape[1] / 2, a.shape[0] / 2
    keys = [(N0, (W_(cu, cv, -2200), W_(cu, cv, 0), 2200.0, (-ey[0], -ey[1], 0))),
            (N0 + 22, (W_(cu, cv, -2200), W_(cu, cv, 0), 2200.0, (-ey[0], -ey[1], 0))),
            (N0 + 110, (W_(260, cv + 420, -150), W_(760, cv - 20, 40), 950.0, (0, 0, -1))),
            (N0 + 160, (W_(760, cv + 380, -120), W_(1300, cv - 40, 40), 950.0, (0, 0, -1))),     # skimming over the trenches
            (N0 + 219, (W_(cu - 150, cv + 1150, -820), W_(cu + 40, cv, 30), 1250.0, (0, 0, -1)))]  # the word in the world
    for (a_, A), (b, Bk) in zip(keys, keys[1:]):
        if a_ <= n <= b:
            x = C.ease5((n - a_) / (b - a_)); up = np.asarray(A[3], float) * (1 - x) + np.asarray(Bk[3], float) * x
            return C.lerp(A[0], Bk[0], x), C.lerp(A[1], Bk[1], x), C.lerp(A[2], Bk[2], x), up
    return keys[-1][1]
def frame(n, extra=None):
    eye, tgt, f, up = camera(n); cam = r3.Cam(eye, tgt, f, up=up)
    if extra is None and n < N0 + 60:
        import seqC; P, col, sp = seqC.cards(n); cam0 = seqC.cam_top(); extra = (P, col * 0.85, sp)
    img, fr = render(cam, present(n), extra=extra)
    return L.finish(L.grade(img, expo=1.1), n)
