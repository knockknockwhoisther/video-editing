"""NOW IS A SURFACE V3: 'inside every image is another time'. One continuous flight, no cuts until the hard stop.
The bass moves us (travel P integrated from low-end energy per phrase); the bass break stops travel and freezes every
world; the pull-back runs through silence; the downbeat at 146.31 s brings every world back to life at once."""
import numpy as np, cv2, sys, os, functools, math
import tunnel as T, worlds, tele, core as C, look as L
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
NF, NSTOP = 1480, 1440
BRK0, BRK1 = 587, 695
def clock(n):
    """world time: runs with the film, stands still in the bass break"""
    if n < BRK0: return float(n)
    if n < BRK1: return BRK0 + 3.0 * C.smooth(0, 1, (n - BRK0) / 18)        # decelerates and stops
    return BRK0 + 3.0 + (n - BRK1)
KEYS = [(0, 0.0), (214, 0.0), (440, 1.0), (587, 2.0), (695, 2.0), (800, 3.0), (980, 4.0), (1110, 5.0), (1140, 5.0), (1335, 0.0)]
@functools.lru_cache(maxsize=1)
def travel_table():
    m = C.music(); P = np.zeros(NF)
    for (a, pa), (b, pb) in zip(KEYS, KEYS[1:]):
        ns = np.arange(a, b + 1)
        if pb > pa:        # forward travel happens when the low end plays: cumulative bass energy, eased
            e = np.array([C.env(n, 'low') ** 2 + 0.08 for n in ns]); cum = np.cumsum(e); cum = (cum - cum[0]) / (cum[-1] - cum[0])
            cum = 0.5 * cum + 0.5 * np.array([C.smooth(0, 1, x) for x in np.linspace(0, 1, len(ns))])
            P[a:b + 1] = pa + (pb - pa) * cum
        elif pb < pa:      # the pull-back: one long breath, fast through the middle worlds
            x = np.linspace(0, 1, len(ns)); P[a:b + 1] = pa + (pb - pa) * (0.75 * x + 0.25 * np.array([C.smooth(0, 1, v) for v in x]))   # an even breath: about 1.5 s per world
        else: P[a:b + 1] = pa
    P[KEYS[-1][0]:] = KEYS[-1][1]; return P
@functools.lru_cache(maxsize=1)
def W(): return worlds.build()
# -------------------------------------------------- ZINDAGI written only in time (the opening)
@functools.lru_cache(maxsize=1)
def word_mask():
    m = sx.text_mask('ZINDAGI', '/mnt/skills/examples/canvas-design/canvas-fonts/Boldonse-Regular.ttf', 150, tracking=26)
    return m.astype(np.float32)
def letters(n, base):
    if not (50 <= n < 260): return base
    w0 = W()[0]; t = w0.t(clock(n)); a = C.smooth(50, 120, n) * (1 - C.smooth(200, 250, n)); D = 34 * a
    if D < 0.5: return base
    m = word_mask(); h, w = m.shape; anc = w0.anchor(t) + np.array([180.0, -95.0])      # sits on the skyline, follows it
    full = np.zeros((1080, 1920), np.float32); x0, y0 = int(anc[0] - w / 2), int(anc[1] - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(1920, x0 + w), min(1080, y0 + h)
    if xb <= xa or yb <= ya: return base
    full[ya:yb, xa:xb] = m[ya - y0:yb - y0, xa - x0:xb - x0]
    far = w0.far(clock(n)); full = cv2.GaussianBlur(full, (0, 0), 0.8) * np.clip(far * 1.6 - 0.3, 0, 1)   # nearer things stand in front of the word
    M = tele.H_between('causeway', t, min(128.5, t + D)).astype(np.float32)
    fut = cv2.warpPerspective(C.tsample('causeway', min(128.5, t + D)), M, (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    fut = np.clip((fut - 0.5) * 1.08 + 0.53, 0, 1) * np.array([1.07, 1.0, 0.9], np.float32)       # the future is printed warmer
    k = (full * a)[..., None]; return base * (1 - k) + fut * k
def frame(n):
    if n >= NSTOP:
        if n < NSTOP + 8: return np.zeros((1080, 1920, 3), np.float32)
        a = C.smooth(NSTOP + 8, NSTOP + 20, n) * (1 - C.smooth(NF - 10, NF - 1, n))
        m = sx.text_mask('NOW IS A SURFACE', '/mnt/skills/examples/canvas-design/canvas-fonts/InstrumentSans-Regular.ttf', 44, tracking=14)
        img = np.zeros((1080, 1920, 3), np.float32); h, w = m.shape; img[540 - h // 2:540 - h // 2 + h, 960 - w // 2:960 - w // 2 + w] = m[..., None] * 0.9
        return L.grain(img * a, n, 0.008).clip(0, 1)
    P = float(travel_table()[n]); cn = clock(n)
    emerge = C.smooth(205, 300, n) if n < 1100 else 1.0             # nothing is inside the first image until the bass arrives
    img = T.render(W(), P, cn, depth=4 if n >= 1300 else 3, emerge=emerge)
    if P < 0.05: img = letters(n, img)
    # print density: deeper worlds are printed a little denser (analogue generation loss), the outer world is clean
    return L.finish(L.grade(img, expo=0.95), n, gr=0.02, hal=0.14)
if __name__ == '__main__':
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF - 1)
    sx.render('/home/user/video-editing/now3/build/frames', range(a, b + 1), frame, workers=int(os.environ.get('WORKERS', 4)))
