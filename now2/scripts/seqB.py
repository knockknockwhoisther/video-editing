"""SEQUENCE B (film 0-300): THE ENVIRONMENT LOSES ITS PRESENT.
Time is assigned by depth. Each pixel shows the shot at s = present - lag(x, y), where the lag is a smooth function
of the estimated depth. Because the drone flies forward, the past is literally further away: a far region that lags
is a region seen from further back, so the city recedes while the road keeps arriving. Space stretches through time
with no masks or strips: the only edges are the world's own depth edges.
Then a front of time travels through depth from the horizon to the lens, carrying the next shot in with it."""
import numpy as np, cv2, math
import core as C, look as L
NB = 300
def causeway_t(n): return 4 + n * 0.58                     # 0.58x: the opening breathes
def rider_t(n): return 2 + (n - 190) * 0.42
def lag_causeway(n, D):
    """D: 0 near .. 1 far. Returns lag in source frames."""
    A = 46 * C.smooth(40, 135, n)                          # the horizon falls behind
    L0 = A * D ** 1.6
    # a slow wave of time travelling from horizon to lens (not on the beat: the image keeps its own clock)
    ph = (n - 110) / 95.0
    w = C.smooth(105, 135, n) * 9 * np.sin(2 * np.pi * (D * 2.6 + ph)) * D ** 0.7
    return np.maximum(L0 + w, 0)
def far(name, t, blur=6):
    d = C.depth(name, t, blur); return np.clip(1 - d, 0, 1) ** 1.2
def causeway(n):
    t = causeway_t(n); D = far('causeway', t)
    s = t - lag_causeway(n, D); return C.tsample('causeway', s), D
def rider(n):
    t = rider_t(n); D = far('rider', t)
    # she stays present everywhere she has been during the sampled past (no lagged copy of her can appear)
    mm = np.max([C.matte('rider', t - k) for k in range(0, 15, 2)], axis=0)
    m = cv2.GaussianBlur(cv2.dilate(mm, np.ones((61, 61), np.uint8)), (0, 0), 18)
    # the skier is the only thing still in the present; the world around her lags with distance from her and with depth
    ys, xs = np.nonzero(m > 0.5); cx, cy = (xs.mean(), ys.mean()) if len(xs) else (960, 600)
    dist = np.sqrt((C.XX - cx) ** 2 + ((C.YY - cy) * 1.6) ** 2)
    A = 13 * C.smooth(210, 262, n)
    lag = A * (1 - np.exp(-np.maximum(dist - 140, 0) / 520)) * (0.45 + 0.55 * D) * (1 - m)
    return C.tsample('rider', t - lag), D
def frame(n):
    if n < 190: img, _ = causeway(n)
    elif n < 222:      # a front of time crosses the depth of the frame, far to near, replacing one shot by the next
        a, Da = causeway(n); b, Db = rider(n); u = C.ease((n - 190) / 32); f = 1.08 - u * 1.2
        Dm = np.maximum(Da, Db * 0.9)
        m = np.clip((Dm - f) / 0.05, 0, 1)[..., None]
        # inside the front the two moments shear past each other along the depth gradient
        img = a * (1 - m) + b * m
        band = np.exp(-((Dm - f) / 0.03) ** 2)[..., None]; img = img * (1 - 0.35 * band) + band * 0.35 * cv2.GaussianBlur(img, (0, 0), 6)
    else: img, _ = rider(n)
    return L.finish(L.grade(img), n)
