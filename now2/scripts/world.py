"""The chase world: reconstructed ground (mosaic of every frame, car removed) + the car's path on it + the ribbon:
each source frame's strip of road under the car, as points that remember which frame they came from.
World coords: x, y = ground pixels (frame-0 full-res scale), z = 0 on the ground, negative z = up."""
import numpy as np, cv2, sys, os, functools
sys.path.insert(0, '/home/user/video-editing/now/scripts'); import vol
import r3
B = '/home/user/video-editing/now2/build'
V = vol.load('chase'); T = len(V); Hs = np.load(f'{B}/chase_H.npy')
OX, OY, GW, GH = -1400.0, -1100.0, 4400, 3400      # ground texture window in world px (1 texel = 1 world px)
def matte(k):
    p = f'{B}/matte/chase.npy'
    if os.path.exists(p):
        m = np.load(p, mmap_mode='r')
        if m[k].max() > 0: return np.asarray(m[k])
    return np.load('/home/user/video-editing/now/analysis/subjects.npz')['car'][k] * 255
def to_world(k, xy): p = np.c_[xy, np.ones(len(xy))] @ Hs[k].T; return p[:, :2] / p[:, 2:]
@functools.lru_cache(maxsize=1)
def path():
    """car centre per frame in world coords (from the matte), smoothed; arc length."""
    c = []
    for k in range(T):
        m = cv2.resize(matte(k), (1920, 1080)) > 128
        ys, xs = np.nonzero(m); c.append(to_world(k, np.array([[xs.mean(), ys.mean()]]))[0] if len(xs) > 30 else [np.nan, np.nan])
    c = np.array(c); ok = np.isfinite(c[:, 0]); idx = np.arange(T)
    c = np.stack([np.interp(idx, idx[ok], c[ok, 0]), np.interp(idx, idx[ok], c[ok, 1])], 1)
    from scipy.ndimage import gaussian_filter1d
    c = np.stack([gaussian_filter1d(c[:, 0], 2.5), gaussian_filter1d(c[:, 1], 2.5)], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    return c, s
@functools.lru_cache(maxsize=1)
def mosaic():
    p = f'{B}/chase_ground.npy'
    if os.path.exists(p): return np.load(p)
    tex = np.zeros((GH, GW, 3), np.float32); wsum = np.zeros((GH, GW), np.float32)
    Tm = np.array([[1, 0, -OX], [0, 1, -OY], [0, 0, 1.0]])
    for k in range(T):
        img = np.asarray(V[k]).astype(np.float32) / 255
        keep = (cv2.dilate(cv2.resize(matte(k), (1920, 1080)), np.ones((61, 61), np.uint8)) < 60).astype(np.float32)
        yy = np.linspace(0, 1, 1080)[:, None]; keep = keep * np.clip(yy * 3, 0, 1) ** 1 * np.ones((1, 1920), np.float32)  # top rows of oblique frames: far, soft
        Hw = Tm @ Hs[k]; w = cv2.warpPerspective(img, Hw, (GW, GH), flags=cv2.INTER_LINEAR); a = cv2.warpPerspective(keep, Hw, (GW, GH), flags=cv2.INTER_LINEAR)
        det = abs(np.linalg.det(Hs[k][:2, :2])); wt = a * (1.0 / max(det, 0.05)) ** 1.5      # prefer the closest (most detailed) view
        tex += w * wt[..., None]; wsum += wt
    tex = tex / (wsum[..., None] + 1e-6); tex[wsum < 1e-4] = 0
    valid = (wsum > 1e-4).astype(np.uint8); valid = cv2.morphologyEx(valid, cv2.MORPH_OPEN, np.ones((25, 25), np.uint8))
    dist = cv2.distanceTransform(valid, cv2.DIST_L2, 5); fade = np.clip(dist / 260, 0, 1) ** 1.5   # the unfilmed edge dissolves
    tex = tex * cv2.GaussianBlur(fade, (0, 0), 6)[..., None] + 1e-4 * valid[..., None]
    np.save(p, tex.astype(np.float16)); return tex.astype(np.float16)
def ground(fr, tex=None, live=None, hole=None, edge=160.0):
    """exact plane render: each pixel's ray hits z=0; texture lookup; fills img/zb/pos where nearer."""
    c = fr.cam; h, w = c.h, c.w
    if tex is None: tex = mosaic()
    u, v = np.meshgrid(np.arange(w, dtype=np.float32) - w / 2 + 0.5, np.arange(h, dtype=np.float32) - h / 2 + 0.5)
    d_cam = np.stack([u / c.f, v / c.f, np.ones_like(u)], -1); d = d_cam @ c.R.astype(np.float32)   # world dir per pixel
    o = c.eye.astype(np.float32); tt = -o[2] / np.where(np.abs(d[..., 2]) < 1e-6, 1e-6, d[..., 2])
    ok = tt > 0; P = o + d * tt[..., None]; z = tt                         # camera z == tt because d_cam has z=1
    mx = (P[..., 0] - OX).astype(np.float32); my = (P[..., 1] - OY).astype(np.float32)
    col = cv2.remap(np.asarray(tex, np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    if live is not None:
        lk, la = live           # project the live frame lk onto the ground (it is the present), alpha la
        Hi = np.linalg.inv(Hs[lk]); q = np.stack([P[..., 0], P[..., 1], np.ones_like(mx)], -1) @ Hi.T.astype(np.float32)
        sx = (q[..., 0] / q[..., 2]).astype(np.float32); sy = (q[..., 1] / q[..., 2]).astype(np.float32)
        img = np.asarray(V[lk]).astype(np.float32) / 255; lc = cv2.remap(img, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        e = np.minimum.reduce([sx, 1919 - sx, sy, 1079 - sy]); a = (np.clip(e / edge, 0, 1) * (q[..., 2] > 0) * la)[..., None]
        col = col * (1 - a) + lc * a
    a = np.clip(col.sum(-1, keepdims=True) * 6, 0, 1); col = col + (1 - a) * np.array([0.2, 0.165, 0.135], np.float32)   # unfilmed ground = haze
    m = ok & (z < fr.zb) & (z < 60000)
    if hole is not None: m = m & ~hole(P[..., 0], P[..., 1])
    fr.img[m] = col[m]; fr.zb[m] = z[m]; fr.pos[m] = P[m]
    return fr
