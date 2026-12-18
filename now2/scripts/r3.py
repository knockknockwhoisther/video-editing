"""r3: a small deferred point renderer (numba). Everything in V2 is made of image samples placed in 3D.
splat() writes albedo / depth / world-position buffers with a z-test and per-point footprints scaled to projected
spacing (no holes); shade() turns those buffers into a lit, physical image: normals from the position buffer, a real
cast-shadow test against a light-view depth map, screen-space ambient occlusion, atmospheric depth."""
import numpy as np, numba as nb, cv2, math
W, H = 1920, 1080
def look_at(eye, tgt, up=(0, 0, 1)):
    eye = np.asarray(eye, np.float64); f = np.asarray(tgt, np.float64) - eye; f /= np.linalg.norm(f)
    up = np.asarray(up, np.float64); r = np.cross(f, up)
    if np.linalg.norm(r) < 1e-6: r = np.cross(f, np.array([0, 1.0, 0]))
    r /= np.linalg.norm(r); u = np.cross(r, f)
    R = np.stack([r, -u, f]); return R, -R @ eye          # camera: x right, y down, z forward
class Cam:
    def __init__(s, eye, tgt, f, up=(0, 0, 1), w=W, h=H):
        s.R, s.t = look_at(eye, tgt, up); s.f = float(f); s.w, s.h = w, h; s.eye = np.asarray(eye, np.float64)
@nb.njit(cache=True, fastmath=True)
def _splat(P, C, sp, R, t, f, cx, cy, w, h, img, zb, pos, minfp, maxfp):
    n = P.shape[0]
    for i in range(n):
        x = R[0, 0] * P[i, 0] + R[0, 1] * P[i, 1] + R[0, 2] * P[i, 2] + t[0]
        y = R[1, 0] * P[i, 0] + R[1, 1] * P[i, 1] + R[1, 2] * P[i, 2] + t[1]
        z = R[2, 0] * P[i, 0] + R[2, 1] * P[i, 1] + R[2, 2] * P[i, 2] + t[2]
        if z < 1.0: continue
        u = f * x / z + cx; v = f * y / z + cy
        fp = sp[i] * f / z * 1.2
        if fp < minfp: fp = minfp
        if fp > maxfp: fp = maxfp
        r = fp * 0.5
        u0 = int(math.floor(u - r + 0.5)); u1 = int(math.floor(u + r + 0.5)); v0 = int(math.floor(v - r + 0.5)); v1 = int(math.floor(v + r + 0.5))
        if u1 <= u0: u1 = u0 + 1
        if v1 <= v0: v1 = v0 + 1
        if u1 <= 0 or v1 <= 0 or u0 >= w or v0 >= h: continue
        if u0 < 0: u0 = 0
        if v0 < 0: v0 = 0
        if u1 > w: u1 = w
        if v1 > h: v1 = h
        for yy in range(v0, v1):
            for xx in range(u0, u1):
                if z < zb[yy, xx]:
                    zb[yy, xx] = z; img[yy, xx, 0] = C[i, 0]; img[yy, xx, 1] = C[i, 1]; img[yy, xx, 2] = C[i, 2]
                    pos[yy, xx, 0] = P[i, 0]; pos[yy, xx, 1] = P[i, 1]; pos[yy, xx, 2] = P[i, 2]
class Frame:
    def __init__(s, cam, bg=(0.0, 0.0, 0.0)):
        s.cam = cam; h, w = cam.h, cam.w
        s.img = np.empty((h, w, 3), np.float32); s.img[:] = bg; s.zb = np.full((h, w), np.inf, np.float32); s.pos = np.zeros((h, w, 3), np.float32)
    def add(s, P, C, sp=1.0, minfp=1.0, maxfp=24.0):
        if len(P) == 0: return s
        sp = np.broadcast_to(np.asarray(sp, np.float32), (len(P),)).copy()
        c = s.cam; _splat(np.ascontiguousarray(P, np.float32), np.ascontiguousarray(C, np.float32), sp, c.R, c.t, c.f, c.w / 2, c.h / 2, c.w, c.h, s.img, s.zb, s.pos, minfp, maxfp)
        return s
    @property
    def mask(s): return np.isfinite(s.zb)
# ---------------------------------------------------------------- shading
def normals(pos, mask, eye, k=2):
    p = cv2.GaussianBlur(pos, (0, 0), 1.2)
    dx = np.roll(p, -k, 1) - np.roll(p, k, 1); dy = np.roll(p, -k, 0) - np.roll(p, k, 0)
    n = np.cross(dx, dy); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    v = np.asarray(eye, np.float32) - pos; n = np.where(((n * v).sum(2, keepdims=True) < 0), -n, n)   # face the camera
    return n
@nb.njit(cache=True)
def _lightmap(P, R, t, scale, cx, cy, w, h, zb):
    for i in range(P.shape[0]):
        x = R[0, 0] * P[i, 0] + R[0, 1] * P[i, 1] + R[0, 2] * P[i, 2] + t[0]
        y = R[1, 0] * P[i, 0] + R[1, 1] * P[i, 1] + R[1, 2] * P[i, 2] + t[1]
        z = R[2, 0] * P[i, 0] + R[2, 1] * P[i, 1] + R[2, 2] * P[i, 2] + t[2]
        u = int(x * scale + cx); v = int(y * scale + cy)
        for yy in range(v - 1, v + 2):
            for xx in range(u - 1, u + 2):
                if 0 <= xx < w and 0 <= yy < h and z < zb[yy, xx]: zb[yy, xx] = z
class Light:
    """orthographic sun: shadow map built from occluder points (the things that cast shadows)."""
    def __init__(s, direction, center, extent, res=2048):
        d = np.asarray(direction, np.float64); d /= np.linalg.norm(d); s.d = d
        s.R, s.t = look_at(np.asarray(center) - d * 5000, center); s.res = res; s.scale = res / extent; s.zb = np.full((res, res), np.inf, np.float32)
    def occluders(s, P):
        if len(P): _lightmap(np.ascontiguousarray(P, np.float32), s.R, s.t, s.scale, s.res / 2, s.res / 2, s.res, s.res, s.zb)
        return s
    def visible(s, pos, bias=6.0):
        p = pos.reshape(-1, 3) @ s.R.T + s.t; u = (p[:, 0] * s.scale + s.res / 2); v = (p[:, 1] * s.scale + s.res / 2)
        zb = cv2.GaussianBlur(np.where(np.isfinite(s.zb), s.zb, 1e9).astype(np.float32), (0, 0), 0.8)
        m = cv2.remap(zb, u.reshape(pos.shape[:2]).astype(np.float32), v.reshape(pos.shape[:2]).astype(np.float32), cv2.INTER_LINEAR, borderValue=1e9)
        lit = (p[:, 2].reshape(pos.shape[:2]) <= m + bias).astype(np.float32)
        return cv2.GaussianBlur(lit, (0, 0), 1.6)
def ssao(zb, mask, r=18, strength=0.9):
    z = np.where(mask, zb, 0).astype(np.float32); zbl = cv2.GaussianBlur(z, (0, 0), r); wbl = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), r) + 1e-6
    zm = zbl / wbl; occ = np.clip((z - zm) / (zm * 0.03 + 1e-3), 0, 1) * mask        # pixels behind their surroundings
    return 1 - strength * cv2.GaussianBlur(occ.astype(np.float32), (0, 0), 2)
def shade(fr, light=None, amb=0.45, key=0.75, ao=0.8, sky=(0.0, 0.0, 0.0), fog=None, nrm=True):
    m = fr.mask; img = fr.img.copy()
    k = np.ones(m.shape, np.float32)
    if nrm:
        n = normals(fr.pos, m, fr.cam.eye)
        if light is not None: k = np.clip(-(n @ light.d.astype(np.float32)), 0, 1)
        else: k = np.clip(np.abs(n[..., 2]), 0, 1)
    if light is not None: k = k * light.visible(fr.pos)
    a = ssao(fr.zb, m, strength=ao) if ao else 1.0
    out = img * (amb + key * k)[..., None] * (a[..., None] if ao else 1.0)
    if fog is not None:
        d0, d1, col = fog; z = np.where(m, fr.zb, d1); fz = np.clip((z - d0) / (d1 - d0), 0, 1)[..., None]
        out = out * (1 - fz) + np.asarray(col, np.float32) * fz
    out = np.where(m[..., None], out, np.asarray(sky, np.float32))
    return out
def ray_dirs(cam):
    u, v = np.meshgrid(np.arange(cam.w, dtype=np.float32) - cam.w / 2 + 0.5, np.arange(cam.h, dtype=np.float32) - cam.h / 2 + 0.5)
    d = np.stack([u / cam.f, v / cam.f, np.ones_like(u)], -1) @ cam.R.astype(np.float32); return d / np.linalg.norm(d, axis=2, keepdims=True)
def atmosphere(img, fr, up=(0, 0, -1), haze=(0.34, 0.27, 0.21), deep=(0.022, 0.034, 0.058), d0=1800, d1=5200, dens=0.85):
    """sky by view elevation + aerial perspective toward the haze colour (warm dusk at the horizon, cool dark above)"""
    d = ray_dirs(fr.cam); e = d @ np.asarray(up, np.float32)
    k = np.clip(e / 0.55, 0, 1) ** 0.45; sky = np.asarray(haze, np.float32) * (1 - k[..., None]) + np.asarray(deep, np.float32) * k[..., None]
    m = fr.mask[..., None]; z = np.where(fr.mask, fr.zb, d1)
    f = (np.clip((z - d0) / (d1 - d0), 0, 1) ** 1.3 * dens)[..., None]
    return np.where(m, img * (1 - f) + sky * f, sky)
