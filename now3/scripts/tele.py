"""P1 'the future is inside the image': frame t shows, in its far region, frame t+D registered into its own coordinates,
which in turn shows t+2D, ... The seam is a soft band on a depth contour, so static scenery stays continuous and only
moving things (cars, water, people) betray that the centre of the picture is in the future."""
import numpy as np, cv2, sys, functools
sys.path.insert(0, '/home/user/video-editing/now2/scripts'); import core as C
@functools.lru_cache(maxsize=None)
def Hs(name): return np.load(f'/home/user/video-editing/now3/build/H_{name}.npy')
def H_between(name, a, b):
    """maps frame b -> frame a coordinates (b > a), product of consecutive homographies, fractional ends by interpolation"""
    H = Hs(name); M = np.eye(3); i = a
    while i < b - 1e-6:
        k = int(np.floor(i)); f = min(b, k + 1) - i
        Hk = H[min(k, len(H) - 1)]; Hf = np.eye(3) * (1 - f) + Hk * f; M = M @ Hf; i = k + 1 if f > 0 else i + 1
    return M / M[2, 2]
def far(name, t, lo, hi):
    d = C.depth(name, t, 4); return np.clip((np.quantile(d, hi) - d) / max(np.quantile(d, hi) - np.quantile(d, lo), 1e-3), 0, 1)
def frame(name, t, D, K=3, band=(0.35, 0.6), feather=140, sample=None):
    T = len(C.V(name)); sample = sample or (lambda tt: C.tsample(name, tt))
    times = [min(t + k * D, T - 1.01) for k in range(K + 1)]
    img = sample(times[-1])
    for k in range(K - 1, -1, -1):
        ta, tb = times[k], times[k + 1]
        if tb - ta < 0.5: continue
        M = H_between(name, ta, tb).astype(np.float32)
        fut = cv2.warpPerspective(img, M, (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        foot = cv2.warpPerspective(np.ones((1080, 1920), np.float32), M, (1920, 1080))
        edge = cv2.distanceTransform((foot > 0.5).astype(np.uint8), cv2.DIST_L2, 5); a = np.clip(edge / feather, 0, 1)
        a = a * C.smooth(0, 1, 0) if False else a * np.clip((far(name, ta, *band) - 0.15) / 0.5, 0, 1)
        a = cv2.GaussianBlur(a, (0, 0), 6)[..., None]
        img = sample(ta) * (1 - a) + fut * a
    return img
