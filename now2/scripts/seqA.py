"""SEQUENCE A (film 300-587): TIME BECOMES PHYSICAL.
The road the car has crossed peels off the ground. Every slice of the ribbon is the strip of road under the car in
the frame when the car was there (a 3D slit-scan: the ribbon is the car's history, sampled from the footage itself).
The older a slice, the higher it has risen and the more it has turned, so the past stands up out of the reconstructed
ground as a twisting ramp that casts real shadows on the lot. The camera starts as the original shot (frame 0
reproduced exactly), descends, and flies under and along the structure. Before the break it loosens into fragments."""
import numpy as np, cv2, math, os, functools
import core as C, look as L, r3, world as Wd
from scipy.ndimage import gaussian_filter1d
N0, N1 = 325, 587; NBRK = 695
UP = np.array([0, 0, -1.0])
@functools.lru_cache(maxsize=1)
def ribbon(du=0.5, half=66.0):
    p = f'{Wd.B}/ribbon.npz'
    if os.path.exists(p): z = np.load(p); return {k: z[k] for k in z.files}
    c, s = Wd.path(); T = len(c)
    tg = np.gradient(c, axis=0); tg = np.stack([gaussian_filter1d(tg[:, 0], 3), gaussian_filter1d(tg[:, 1], 3)], 1); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    nm = np.stack([-tg[:, 1], tg[:, 0]], 1)
    u = np.arange(s[0], s[-1], du); kf = np.interp(u, s, np.arange(T))            # fractional frame per slice
    cx = np.interp(kf, np.arange(T), c[:, 0]); cy = np.interp(kf, np.arange(T), c[:, 1])
    nx = np.interp(kf, np.arange(T), nm[:, 0]); ny = np.interp(kf, np.arange(T), nm[:, 1])
    v = np.arange(-half, half + 1e-6, du)
    U, Vv = np.meshgrid(np.arange(len(u)), v, indexing='ij')
    gx = cx[U] + nx[U] * Vv; gy = cy[U] + ny[U] * Vv; K = np.round(kf[U]).astype(np.int32)
    col = np.zeros(gx.shape + (3,), np.float32)
    for k in range(T):                                                                # colour from the frame of that slice
        m = K == k
        if not m.any(): continue
        Hi = np.linalg.inv(Wd.Hs[k]); q = np.stack([gx[m], gy[m], np.ones(m.sum())], 1) @ Hi.T; sx_, sy_ = q[:, 0] / q[:, 2], q[:, 1] / q[:, 2]
        img = np.asarray(Wd.V[k]).astype(np.float32) / 255
        col[m] = cv2.remap(img, sx_.astype(np.float32)[None], sy_.astype(np.float32)[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0]
    out = dict(gx=gx.astype(np.float32).ravel(), gy=gy.astype(np.float32).ravel(), kf=kf[U].astype(np.float32).ravel(), v=Vv.astype(np.float32).ravel(),
               nx=nx[U].astype(np.float32).ravel(), ny=ny[U].astype(np.float32).ravel(), col=col.reshape(-1, 3), u=U.astype(np.float32).ravel() * du)
    np.savez(p, **out); return out
def present(n):    # source frame that is "now": 0.31x, then time decelerates through the bass break to a stop
    if n <= N1: return max(0.0, (n - N0) * 0.29)
    u = min(1.0, (n - N1) / (NBRK - N1 - 20)); return min(91.5, (N1 - N0) * 0.29 + 0.29 * (NBRK - N1 - 20) * (u - u * u / 2))
def lift(age, n):
    e = C.env(n, 'low')
    return 8.0 * age + 0.11 * age ** 2 * (0.85 + 0.3 * e)
def geometry(n, frag=0.0):
    R = ribbon(); p = present(n); age = p - R['kf']; vis = age >= 0
    a = age[vis]; v = R['v'][vis]; th = a * 0.075 * C.smooth(N0, N0 + 60, n)        # twist grows with age
    h = lift(a, n) * C.smooth(N0 + 10, N0 + 70, n)
    x = R['gx'][vis] + R['nx'][vis] * v * (np.cos(th) - 1); y = R['gy'][vis] + R['ny'][vis] * v * (np.cos(th) - 1); z = -(h + v * np.sin(th))
    P = np.stack([x, y, z], 1).astype(np.float32); col = R['col'][vis]
    if frag > 0:     # the structure loosens into its own samples: displacement grows with age, coherent in chunks
        cid = (R['u'][vis] // 6).astype(np.int64) * 131 + (v // 6).astype(np.int64)
        rng = np.random.default_rng(5); tbl = rng.standard_normal((4096, 3)).astype(np.float32)
        P = P + tbl[cid % 4096] * (frag * (12 + a[:, None] * 2.5))
    return P, col
def camera(n):
    """returns eye, target, f, up. Starts as the source frame 0 exactly (top-down, world = frame-0 pixels)."""
    c, s = Wd.path(); p = present(n); k = int(min(91, p)); car = np.r_[np.interp(p, np.arange(len(c)), c[:, 0]), np.interp(p, np.arange(len(c)), c[:, 1]), 0]
    tg = c[min(k + 4, len(c) - 1)] - c[max(k - 4, 0)]; tg = tg / (np.linalg.norm(tg) + 1e-9); nm = np.array([-tg[1], tg[0]])
    Z = (0, 0, -1.0)
    top = (np.array([960.0, 540, -1400]), np.array([960.0, 540, 0]), 1400.0, (0, -1.0, 0))
    low = (car + np.r_[-tg * 330 + nm * 230, -300], car + np.r_[tg * 120, -70], 1100.0, Z)
    side = (car + np.r_[-tg * 150 - nm * 750, -420], car + np.r_[-tg * 380, -330], 1050.0, Z)
    back = (car + np.r_[tg * 420 + nm * 170, -170], car + np.r_[-tg * 300, -230], 1000.0, Z)   # the present in front, its past rising behind
    keys = [(N0, top), (N0 + 28, top), (N0 + 105, low), (N0 + 160, low), (N0 + 205, side), (N1, back), (NBRK, back)]
    for (a_, A), (b, Bk) in zip(keys, keys[1:]):
        if a_ <= n <= b:
            x = C.ease5((n - a_) / (b - a_)) if b > a_ else 1
            up = np.asarray(A[3]) * (1 - x) + np.asarray(Bk[3]) * x
            return C.lerp(A[0], Bk[0], x), C.lerp(A[1], Bk[1], x), C.lerp(A[2], Bk[2], x), up
    return keys[-1][1]
def frame(n, frag=None):
    eye, tgt, f, up = camera(n); cam = r3.Cam(eye, tgt, f, up=up); fr = r3.Frame(cam, bg=(0, 0, 0))
    frag = C.smooth(N1 + 20, NBRK, n) * 0.6 if frag is None else frag
    P, col = geometry(n, frag)
    fr.add(P, col, sp=0.85, minfp=1.0, maxfp=12)
    p = present(n); Wd.ground(fr, live=(int(round(p)), 1.0), edge=4 + 156 * C.smooth(N0 + 20, N0 + 60, n))
    sun = r3.Light((0.55, 0.32, 0.77), center=np.r_[Wd.path()[0][int(p)], 0], extent=2600, res=2048).occluders(P)
    img = r3.shade(fr, sun, amb=0.55, key=0.7, ao=0.5, sky=(0.0, 0.0, 0.0))
    img = r3.atmosphere(img, fr)
    return L.finish(L.grade(img, expo=1.05), n)
