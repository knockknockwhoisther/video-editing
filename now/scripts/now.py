"""NOW IS A SURFACE: core library.
A shot is a block of time V[t,y,x]. An image is the intersection of a surface s(x,y) (in frames) with a reel of
blocks laid end to end. All transformations in the film are changes to the surface, its spatial offsets, or the
camera looking at the blocks from outside."""
import numpy as np, cv2, math, functools, sys
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
import vol
W, H, FPS = 1920, 1080, 24000 / 1001
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
@functools.lru_cache(maxsize=16)
def V(name): return vol.load(name)
@functools.lru_cache(maxsize=16)
def flat(name): v = V(name); return v.reshape(-1, 3)
def sample(name, t, dx=None, dy=None):
    """colour at surface t (H,W float, local frames) of block `name`; bilinear in time, nearest in space
    (with optional sub-pixel spatial offsets resolved bilinearly). Times outside the block are clamped; the returned
    `inside` mask says where real footage exists."""
    v = V(name); T = v.shape[0]
    inside = ((t >= 0) & (t <= T - 1)).astype(np.float32)
    tc = np.clip(t, 0, T - 1 - 1e-4); t0 = tc.astype(np.int64); a = (tc - t0)[..., None]
    if dx is None and dy is None:
        base = YY.astype(np.int64) * W + XX.astype(np.int64)
        f = flat(name); i0 = t0 * (H * W) + base
        out = f[i0].astype(np.float32) * (1 - a) + f[i0 + H * W].astype(np.float32) * a
    else:
        xs = np.clip(XX + (0 if dx is None else dx), 0, W - 1.001); ys = np.clip(YY + (0 if dy is None else dy), 0, H - 1.001)
        xi, yi = xs.astype(np.int64), ys.astype(np.int64); fx, fy = (xs - xi)[..., None], (ys - yi)[..., None]
        f = flat(name); out = 0
        for (oy, ox, w) in ((0, 0, (1 - fx) * (1 - fy)), (0, 1, fx * (1 - fy)), (1, 0, (1 - fx) * fy), (1, 1, fx * fy)):
            b = (np.minimum(yi + oy, H - 1)) * W + np.minimum(xi + ox, W - 1)
            i0 = t0 * (H * W) + b
            out = out + (f[i0].astype(np.float32) * (1 - a) + f[i0 + H * W].astype(np.float32) * a) * w
    return out / 255.0, inside
class Reel:
    """blocks laid end to end along global time g (frames). surface in global frames -> image across blocks."""
    def __init__(self, items):   # items: [(name, local_start, local_end)]
        self.items = items; self.starts = []; g = 0
        for n, a, b in items: self.starts.append(g); g += b - a
        self.length = g
    def image(self, s, dx=None, dy=None, seam=True):
        out = np.zeros((H, W, 3), np.float32); cover = np.zeros((H, W), np.float32); edge = np.zeros((H, W), np.float32)
        for (n, a, b), g0 in zip(self.items, self.starts):
            m = ((s >= g0) & (s < g0 + (b - a))).astype(np.float32)
            if m.max() == 0: continue
            img, _ = sample(n, a + (s - g0), dx, dy); out += img * m[..., None]; cover += m
            if seam: edge += np.abs(cv2.Laplacian(m, cv2.CV_32F))
        return out, cover, np.clip(edge, 0, 1)
def rot_plane(t0, ax, ay, cx=W / 2, cy=H / 2):
    """flat surface through (cx,cy,t0) with time slopes ax, ay (frames per pixel)."""
    return t0 + (XX - cx) * ax + (YY - cy) * ay
