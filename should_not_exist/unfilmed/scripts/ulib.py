"""UNFILMED render library: z-buffered point splatting, look-at cameras, footage-frame placement in 3D."""
import numpy as np, cv2, functools
B = '/home/user/video-editing/should_not_exist/unfilmed/build'
SRC = '/home/user/video-editing/fpv_stress_test/cache/src1k'
C = np.load(f'{B}/cloud.npz')
XYZ, RGB, ATT, KIND = C['xyz'], C['rgb'].astype(np.float32) / 255, C['att'], C['kind']
K0, W0, H0 = C['K'], int(C['W']), int(C['H'])
FR = list(C['frames']); RS, TS = C['R'], C['t']
CENT = np.array([-R.T @ t for R, t in zip(RS, TS)])           # camera centres
def cam_of(f):
    i = FR.index(int(f)); return RS[i], TS[i]
def cam_interp(fs):
    """pose at fractional source frame (linear centre, slerp-ish via matrix blend + orthonormalise)."""
    f0 = int(np.floor(fs)); f1 = min(f0 + 1, FR[-1]); a = fs - f0
    R0, t0 = cam_of(f0); R1, t1 = cam_of(f1)
    c = (-R0.T @ t0) * (1 - a) + (-R1.T @ t1) * a
    R = R0 * (1 - a) + R1 * a; U, _, Vt = np.linalg.svd(R); R = U @ Vt
    return R, -R @ c

def look_at(eye, target, up=np.array([0, -1, 0.0]), roll=0.0):
    """COLMAP convention: camera looks +z, y down. Returns R, t."""
    z = target - eye; z /= np.linalg.norm(z)
    x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    R = np.stack([x, y, z]);
    if roll:
        cr, sr = np.cos(roll), np.sin(roll); R = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]) @ R
    return R, -R @ eye

def splat(R, t, K, w, h, col, size_near=3.0, depth_ref=None):
    """Nearest-wins point splatting. Points nearer than depth_ref get bigger footprints (3x3)."""
    pc = XYZ @ R.T + t; z = pc[:, 2]; ok = z > 1e-3
    uv = pc[ok] @ K.T; u = uv[:, 0] / uv[:, 2]; v = uv[:, 1] / uv[:, 2]; zz = z[ok]; cc = col[ok]
    img = np.zeros((h, w, 3), np.float32); zb = np.full((h, w), np.inf, np.float32)
    order = np.argsort(-zz)
    u, v, zz, cc = u[order], v[order], zz[order], cc[order]
    near = zz < (depth_ref if depth_ref else np.percentile(zz, 30))
    offs = [(0, 0)] + [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0)]
    for dx, dy in offs:
        sel = slice(None) if (dx, dy) == (0, 0) else near
        ui = np.round(u[sel]).astype(int) + dx; vi = np.round(v[sel]).astype(int) + dy
        m = (ui >= 0) & (ui < w) & (vi >= 0) & (vi < h)
        ui, vi, zs, cs = ui[m], vi[m], zz[sel][m], cc[sel][m]
        # far-to-near order already: later writes are nearer -> nearest wins; keep z test vs previous passes
        idx = vi * w + ui
        cur = zb.ravel()[idx]
        win = zs <= cur
        zb.ravel()[idx[win]] = zs[win]; img.reshape(-1, 3)[idx[win]] = cs[win]
    return img, zb

def frustum_corners(R, t, K, d):
    c = -R.T @ t; Ki = np.linalg.inv(K)
    pts = [c + R.T @ (Ki @ np.array([u, v, 1.0])) * d for u, v in ((0, 0), (W0, 0), (W0, H0), (0, H0))]
    return c, np.array(pts)

def project(R, t, K, X):
    pc = np.atleast_2d(X) @ R.T + t; uv = pc @ K.T; return uv[:, :2] / uv[:, 2:3], pc[:, 2]

@functools.lru_cache(maxsize=64)
def footage(f):
    return cv2.imread(f'{SRC}/f{int(f):05d}.jpg')[:, :, ::-1].astype(np.float32) / 255
