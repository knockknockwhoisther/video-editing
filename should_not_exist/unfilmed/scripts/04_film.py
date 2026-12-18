"""UNFILMED prototype: 21 s at 1920x1080, 23.976 fps. Usage: python3 04_film.py [first last]
Timeline (film frames):
  0-59    inside: the original footage, full frame
  60-150  departure: our camera stops at pose 1210, the footage window keeps flying and recedes into the world
  150-300 the backs of things: rise and swing round to look back at the city from behind
  300-420 attention as light: the footage window sweeps back; whatever it lights becomes solid and coloured
  420-470 the hole: we fly to the camera's own position, the one place never seen, and merge with it
  470-503 the original footage again; title
Rendering: z-buffered point splats of the reconstruction (no invented geometry); the footage is a textured
plane on its real solved frustum; colour saturation = occlusion-aware attention (frames that saw the point)."""
import numpy as np, cv2, os, sys, math, time, functools
from PIL import Image, ImageDraw, ImageFont
import ulib as U
OUT = '/home/user/video-editing/should_not_exist/unfilmed/build/frames'; os.makedirs(OUT, exist_ok=True)
W, H = 1920, 1080; FPS = 24000 / 1001; N = 504
K = U.K0.copy()                                     # source is 1920x1080 already
FONT = '/mnt/skills/examples/canvas-design/canvas-fonts/CrimsonPro-Regular.ttf'
FONT_I = '/mnt/skills/examples/canvas-design/canvas-fonts/CrimsonPro-Italic.ttf'

def ease(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def ease5(x): x = min(max(x, 0.0), 1.0); return x * x * x * (x * (x * 6 - 15) + 10)

# ---------------------------------------------------------------- world frame
UP = -np.mean(U.RS[:, 1, :], 0); UP /= np.linalg.norm(UP)
FWD = np.mean(U.RS[:, 2, :], 0); FWD -= UP * (FWD @ UP); FWD /= np.linalg.norm(FWD)
SIDE = np.cross(FWD, UP)
C1210 = U.CENT[U.FR.index(1210)]
MED = np.median(U.XYZ, 0)
FAR = np.percentile(U.XYZ @ FWD, 97)                # depth of the skyline along the flight direction
def along(x): return x @ FWD

# ---------------------------------------------------------------- footage clock (ping-pong through 1150..1279)
def footage_pos(n):
    p = n % 258
    return 1150 + (p if p <= 129 else 258 - p)
def footage_dir(n): return 1 if (n % 258) < 129 else -1

# ---------------------------------------------------------------- virtual camera path
def vcam(n):
    """returns R, t (world->cam) of the virtual camera"""
    if n < 60:
        return U.cam_interp(footage_pos(n))
    R0, t0 = U.cam_of(1210); c0 = -R0.T @ t0; tgt0 = c0 + R0[2] * 12
    # key eyes/targets
    E1 = c0 + UP * 1.5 - FWD * 6.0                                    # pull back behind the drone: the window recedes
    E2 = C1210 + UP * 3 + FWD * 6 + SIDE * 12  # high over the bay, beside the scene
    E3 = C1210 + UP * 2.0 + FWD * (FAR - along(C1210) + 7.0) + SIDE * 1.5   # behind the skyline, looking back
    T3 = C1210 + FWD * 4 + UP * 0.5
    if n < 150:
        a = ease((n - 60) / 90); e = c0 * (1 - a) + E1 * a
        Rf, tf = U.cam_interp(footage_pos(n)); cf = -Rf.T @ tf
        wc = cf + Rf[2] * plane_dist(n)                                  # we stay, but our head follows the window
        b = 1.0
        return U.look_at(e, tgt0 * (1 - b) + wc * b, up=-UP)
    if n < 300:
        a = ease5((n - 150) / 150)
        # quadratic bezier E1 -> E2 -> E3, targets swing from forward to looking back at the camera path
        e = (1 - a) ** 2 * E1 + 2 * (1 - a) * a * E2 + a ** 2 * E3
        tg = (1 - a) ** 2 * (tgt0 + UP * 0.3) + 2 * (1 - a) * a * (MED + UP * 0.5) + a ** 2 * T3
        return U.look_at(e, tg, up=-UP)
    if n < 420:   # hold behind the skyline, slow drift
        a = ease((n - 300) / 120); e = E3 + SIDE * (-5.0 * a) + UP * 0.8 * a
        return U.look_at(e, T3, up=-UP)
    # 420..470: fly into the footage camera and merge
    fp = footage_pos(470); Rf, tf = U.cam_interp(fp); cf = -Rf.T @ tf
    a = ease5((n - 420) / 50)
    E4 = E3 + SIDE * -5.0 + UP * 0.8
    mid = (E4 + cf) / 2 + UP * 3
    e = (1 - a) ** 2 * E4 + 2 * (1 - a) * a * mid + a ** 2 * cf
    tg = (T3 * (1 - a) + (cf + Rf[2] * 12) * a)
    R, t = U.look_at(e, tg, up=-UP)
    if a > 0.85:   # final alignment to the true camera rotation
        b = ease((a - 0.85) / 0.15); Rm = R * (1 - b) + Rf * b; Uu, _, Vt = np.linalg.svd(Rm); R = Uu @ Vt; t = -R @ e
    return R, t

def plane_dist(n):
    if n < 60: return 0.05
    if n < 420: return 0.6 + 5.4 * ease5((n - 60) / 50)                 # window recedes into the middle of the world
    return 0.6 + 5.4 * (1 - ease5((n - 425) / 45))                      # comes back to the lens

# ---------------------------------------------------------------- colour of the world
GREY = (U.RGB @ np.array([0.30, 0.55, 0.15], np.float32))[:, None] * np.array([0.82, 0.84, 0.86], np.float32) * 0.85 + 0.03
ATTN = (U.ATT / U.ATT.max()).astype(np.float32)
SAT = (ATTN ** 1.6 * 0.55)[:, None]

@functools.lru_cache(maxsize=2)
def lit_mask(n):
    """points inside the current footage frustum and in front of it: lit by the travelling window."""
    R, t = U.cam_interp(footage_pos(n)); pc = U.XYZ @ R.T + t; z = pc[:, 2]
    uv = pc @ K.T; u = uv[:, 0] / np.maximum(uv[:, 2], 1e-6); v = uv[:, 1] / np.maximum(uv[:, 2], 1e-6)
    edge = np.minimum.reduce([u, U.W0 - u, v, U.H0 - v]) / 120.0
    return np.clip(edge, 0, 1) * (z > 0.2)

CAMC = U.CENT.mean(0)
OBS = U.XYZ - CAMC; OBS /= np.linalg.norm(OBS, axis=1, keepdims=True)
HOLLOW = np.array([0.10, 0.105, 0.115], np.float32)
def world_colours(n, eye=None):
    s = SAT.copy()
    if n >= 60:
        lit = lit_mask(n)[:, None]
        k = 0.55 if n < 300 else 1.0                                   # in act 4 the light builds reality
        s = np.maximum(s, lit * k)
    col = GREY * (1 - s) + U.RGB * s
    if eye is not None:   # seen from the side no camera saw: hollow, unlit
        vd = U.XYZ - eye; vd /= np.linalg.norm(vd, axis=1, keepdims=True)
        back = np.clip(-(vd * OBS).sum(1) * 3, 0, 1)[:, None]
        col = col * (1 - back) + HOLLOW * back
    return col

# ---------------------------------------------------------------- engraved frame counts
rng = np.random.default_rng(4)
LAB = rng.choice(len(U.XYZ), 34, replace=False)
@functools.lru_cache(maxsize=512)
def glyph(txt, size, italic=False):
    f = ImageFont.truetype(FONT_I if italic else FONT, size); w_ = int(f.getlength(txt)) + 8; h_ = int(size * 1.4)
    im = Image.new('L', (w_, h_), 0); ImageDraw.Draw(im).text((4, 0), txt, font=f, fill=255)
    return np.asarray(im, np.float32) / 255
def put(img, txt, x, y, size, alpha, col=(0.93, 0.92, 0.88), italic=False):
    g = glyph(txt, int(size), italic); h_, w_ = g.shape; x0, y0 = int(x - w_ / 2), int(y - h_ / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w_), min(H, y0 + h_)
    if xa >= xb or ya >= yb: return
    a = g[ya - y0:yb - y0, xa - x0:xb - x0, None] * alpha; img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + np.array(col) * a

def labels(img, R, t, n, zb):
    if n < 75 or n > 440: return
    fade = ease((n - 75) / 25) * (1 - ease((n - 415) / 25))
    uv, z = U.project(R, t, K, U.XYZ[LAB])
    for i, (p, d) in enumerate(zip(uv, z)):
        if d <= 0.5 or not (40 < p[0] < W - 40 and 40 < p[1] < H - 40): continue
        if zb[int(p[1]), int(p[0])] < d * 0.97: continue                    # occluded
        a = fade * float(np.clip(1.6 - d / 16, 0, 1))
        if a <= 0.02: continue
        att = int(U.ATT[LAB[i]])
        if n >= 300 and lit_mask(n)[LAB[i]] > 0.5: att = att + int((n - 300) * 0.9)   # being looked at again
        put(img, f'{att}', p[0], p[1], max(14, min(40, 260 / d)), a)

# ---------------------------------------------------------------- footage window
def window(img, R, t, n, zb=None):
    fp = footage_pos(n); Rf, tf = U.cam_interp(fp); d = plane_dist(n)
    c, corners = U.frustum_corners(Rf, tf, K, d)
    uv, z = U.project(R, t, K, corners)
    if (z <= 0.01).any(): return img, None
    src = U.footage(int(round(fp)))
    Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [U.W0, 0], [U.W0, U.H0], [0, U.H0]]), np.float32(uv))
    warped = cv2.warpPerspective(src, Hm, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(np.ones((U.H0, U.W0), np.float32), Hm, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    if zb is not None:   # depth test: reconstructed points nearer than the window occlude it
        P0 = (corners[0] @ R.T + t); nrm = np.cross(corners[1] - corners[0], corners[3] - corners[0]) @ R.T
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); Ki = np.linalg.inv(K)
        rx = Ki[0, 0] * xx + Ki[0, 2]; ry = Ki[1, 1] * yy + Ki[1, 2]
        zpl = (nrm @ P0) / (nrm[0] * rx + nrm[1] * ry + nrm[2] + 1e-9)
        vis = ((zpl < zb * 1.02) | ~np.isfinite(zb)).astype(np.float32)
        m = m * cv2.GaussianBlur(vis, (0, 0), 1.0)[..., None]
    glow = cv2.GaussianBlur(m[..., 0], (0, 0), 18)[..., None] * 0.35
    img = img + glow * np.array([1.0, 0.95, 0.85]) * (1 - m)
    img = img * (1 - m) + warped * m
    # frustum hairlines from the lens to the window corners (the projector's beam)
    cuv, cz = U.project(R, t, K, c[None])
    if n >= 60 and cz[0] > 0.05:
        ov = np.zeros((H, W), np.float32)
        for q in uv: cv2.line(ov, tuple(np.int32(cuv[0] * 16)), tuple(np.int32(q * 16)), 1.0, 1, cv2.LINE_AA, 4)
        img = img + ov[..., None] * 0.35 * np.array([1.0, 0.95, 0.85])
    return img, (cuv[0], cz[0])

# ---------------------------------------------------------------- the hole: the drone's own volume, never seen
def hole(img, R, t, n):
    if n < 360 or n > 466: return img
    fp = footage_pos(n); Rf, tf = U.cam_interp(fp); c = -Rf.T @ tf
    uv, z = U.project(R, t, K, c[None])
    if z[0] <= 0.05: return img
    r = float(np.clip(9 / z[0], 2, 900)) * ease((n - 360) / 20)
    m = np.zeros((H, W), np.float32)
    # a drone-shaped absence: body + four arms
    ctr = uv[0]; arm = r * 1.6
    cv2.circle(m, tuple(np.int32(ctr * 16)), int(r * 0.6 * 16), 1.0, -1, cv2.LINE_AA, 4)
    for ang in (45, 135, 225, 315):
        e = ctr + arm * np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang)) * 0.6])
        cv2.line(m, tuple(np.int32(ctr * 16)), tuple(np.int32(e * 16)), 1.0, max(1, int(r * 0.22)), cv2.LINE_AA, 4)
        cv2.circle(m, tuple(np.int32(e * 16)), int(r * 0.45 * 16), 1.0, -1, cv2.LINE_AA, 4)
    rim = cv2.GaussianBlur(m, (0, 0), 3) - m * 0.98
    return img * (1 - m[..., None]) + np.clip(rim, 0, 1)[..., None] * 0.6

# ---------------------------------------------------------------- frame
def finish(img, n):
    rng_ = np.random.default_rng(n)
    g = cv2.resize(rng_.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H))
    return np.clip(img + g[..., None] * 0.018, 0, 1)

def frame(n):
    if n < 60 or n >= 470:
        img = U.footage(int(round(footage_pos(n)))).copy()
        if n >= 470:
            a = ease((n - 482) / 14) * (1 - ease((n - 500) / 4))
            if a > 0:
                img = img * (1 - 0.72 * a)
                put(img, 'UNFILMED', W / 2, H / 2 - 10, 92, a)
                put(img, 'a world made only of what was seen', W / 2, H / 2 + 70, 40, a * 0.9, italic=True)
        if n < 60 and n >= 48:   # the reconstruction shows through for a breath before departure
            R, t = vcam(n); pts, zb = U.splat(R, t, K, W, H, world_colours(60))
            a = ease((n - 48) / 12) * 0.35; img = img * (1 - a) + pts * a + img * a * (pts.sum(2, keepdims=True) == 0)
        return finish(img, n)
    R, t = vcam(n)
    img, zb = U.splat(R, t, K, W, H, world_colours(n, -R.T @ t))
    img = cv2.GaussianBlur(img, (0, 0), 0.55)
    labels(img, R, t, n, zb)
    img, _ = window(img, R, t, n, zb)
    img = hole(img, R, t, n)
    return finish(img, n)

if __name__ == '__main__':
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, N - 1)
    todo = [n for n in range(a, b + 1) if not os.path.exists(f'{OUT}/{n:05d}.png')]
    t0 = time.time(); pids = []
    for k in range(4):
        ch = todo[k::4]
        if not ch: continue
        pid = os.fork()
        if pid == 0:
            for n in ch:
                im = (np.clip(frame(n), 0, 1) * 255 + 0.5).astype(np.uint8)
                cv2.imwrite(f'{OUT}/{n:05d}.tmp.png', im[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1]); os.replace(f'{OUT}/{n:05d}.tmp.png', f'{OUT}/{n:05d}.png')
            os._exit(0)
        pids.append(pid)
    for p in pids: os.waitpid(p, 0)
    print(f'rendered {len(todo)} frames in {time.time() - t0:.1f}s')
