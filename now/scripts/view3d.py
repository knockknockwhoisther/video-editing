"""3D views of time blocks. World: x right (px), y down (px), z = time * TS (into the screen). A camera at
(W/2, H/2, -D) looking +z with focal length D reproduces the flat image exactly."""
import numpy as np, cv2, functools, math
import now as N
W, H = N.W, N.H; TS = 12.0
def look_at(eye, tgt, up=np.array([0, -1.0, 0])):
    z = tgt - eye; z = z / np.linalg.norm(z); x = np.cross(-up, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    R = np.stack([x, y, z]); return R, -R @ eye
def K(f): return np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.0]])
def proj(R, t, Kf, P):
    pc = np.atleast_2d(P) @ R.T + t; uv = pc @ Kf.T; return uv[:, :2] / uv[:, 2:3], pc[:, 2]
def flat_cam(D=2200.0, zc=0.0): return look_at(np.array([W / 2, H / 2, zc - D]), np.array([W / 2, H / 2, zc])) + (K(D),)
@functools.lru_cache(maxsize=32)
def faces(name):
    v = N.V(name); T = v.shape[0]
    top = np.ascontiguousarray(v[:, 4, :, :]); bot = np.ascontiguousarray(v[:, H - 5, :, :])
    left = np.ascontiguousarray(v[:, :, 4, :].transpose(1, 0, 2)); right = np.ascontiguousarray(v[:, :, W - 5, :].transpose(1, 0, 2))
    return dict(top=top, bot=bot, left=left, right=right, last=np.ascontiguousarray(v[T - 1]), T=T)
def warp_face(canvas, img, quad, R, t, Kf, alpha=1.0, add=False):
    uv, z = proj(R, t, Kf, quad)
    if (z < 5).any(): return canvas
    h, w = img.shape[:2]; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src, np.float32(uv))
    im = cv2.warpPerspective(img.astype(np.float32) / 255 if img.dtype == np.uint8 else img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # mask grown ~1px past the quad so adjacent faces overlap instead of both fading to black along the shared edge
    m = cv2.dilate(cv2.warpPerspective(np.ones((h, w), np.float32), M, (W, H), flags=cv2.INTER_LINEAR), np.ones((3, 3), np.uint8))[..., None] * alpha
    return canvas + im * m if add else canvas * (1 - m) + im * m
def block(canvas, name, R, t, Kf, origin=np.zeros(3), z_from=0.0, front=None, side_alpha=1.0, edges=0.35, tsc=TS, interior=None):
    """block of `name` placed at origin, from local time z_from (frames) to its end; `front` = image at the cut."""
    F = faces(name); T = F['T']; z0 = origin[2] + z_from * tsc; z1 = origin[2] + (T - 1) * tsc; ox, oy = origin[0], origin[1]
    k0 = int(max(0, min(T - 2, z_from)))
    C = lambda x, y, z: np.array([ox + x, oy + y, z])
    quads = {
        'top': (F['top'][k0:], [C(0, 0, z0), C(W, 0, z0), C(W, 0, z1), C(0, 0, z1)], np.array([0, -1, 0])),
        'bot': (F['bot'][k0:], [C(0, H, z0), C(W, H, z0), C(W, H, z1), C(0, H, z1)], np.array([0, 1, 0])),
        'left': (F['left'][:, k0:], [C(0, 0, z0), C(0, 0, z1), C(0, H, z1), C(0, H, z0)], np.array([-1, 0, 0])),
        'right': (F['right'][:, k0:], [C(W, 0, z1), C(W, 0, z0), C(W, H, z0), C(W, H, z1)], np.array([1, 0, 0])),
        'back': (F['last'], [C(W, 0, z1), C(0, 0, z1), C(0, H, z1), C(W, H, z1)], np.array([0, 0, 1])),
        'front': (front, [C(0, 0, z0), C(W, 0, z0), C(W, H, z0), C(0, H, z0)], np.array([0, 0, -1])),
    }
    eye = -R.T @ t; order = []
    for k, (img, q, nrm) in quads.items():
        if img is None: continue
        c = np.mean(q, 0); vis = (nrm @ (eye - c)) > 0
        if not vis: continue
        order.append((np.linalg.norm(eye - c), k, img, q))
    seq = sorted(order, reverse=True)
    if interior is not None:   # inside the block: drawn after the far faces, before the near faces and the cut
        near = [o for o in seq if o[1] == 'front' or o[0] < np.linalg.norm(eye - np.array([ox + W / 2, oy + H / 2, (z0 + z1) / 2]))]
        far = [o for o in seq if o not in near]
        for _, k, img, q in far:
            im = img if k != 'right' else img[:, ::-1]; canvas = warp_face(canvas, im, np.array(q), R, t, Kf, side_alpha)
        canvas = interior(canvas); seq = near
    for _, k, img, q in seq:
        if k in ('right', 'left') and img.shape[1] < 2: continue
        if k in ('top', 'bot') and img.shape[0] < 2: continue
        im = img if k != 'right' else img[:, ::-1]
        canvas = warp_face(canvas, im, np.array(q), R, t, Kf, 1.0 if k == 'front' else side_alpha)
    if edges:
        ov = np.zeros((H, W), np.float32); P = [C(0, 0, z0), C(W, 0, z0), C(W, H, z0), C(0, H, z0), C(0, 0, z1), C(W, 0, z1), C(W, H, z1), C(0, H, z1)]
        uv, z = proj(R, t, Kf, np.array(P))
        if (z > 5).all():
            for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)):
                cv2.line(ov, tuple(np.int32(uv[i] * 16)), tuple(np.int32(uv[j] * 16)), 1.0, 1, cv2.LINE_AA, 4)
            canvas = canvas + ov[..., None] * edges
    return canvas
def splat_add(canvas, P, col, R, t, Kf, size=1.0):
    """additive point splats (for the glowing tube inside a block)."""
    uv, z = proj(R, t, Kf, P); ok = z > 5; u = np.round(uv[ok, 0]).astype(int); v = np.round(uv[ok, 1]).astype(int); c = col[ok]
    m = (u >= 0) & (u < W) & (v >= 0) & (v < H); acc = np.zeros((H * W, 3), np.float32)
    np.add.at(acc, v[m] * W + u[m], c[m]); acc = acc.reshape(H, W, 3)
    acc = cv2.GaussianBlur(acc, (0, 0), size) * 1.2 + cv2.GaussianBlur(acc, (0, 0), 7) * 0.5
    acc = 1 - np.exp(-acc)   # soft saturation: light accumulates without blowing out
    return canvas + acc
