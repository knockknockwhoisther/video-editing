"""Iteration 5 — experiments P4 (S8 LOCK) and P5 (OPENING PAGE): the paper world as a printed object.

A finishing pass on the rendered frames, derived only from each frame's own content, so it moves with the picture:
  - ink (black type and marks, the red rule and wordmark) is debossed into the sheet: a height field from a soft ink
    mask, lit by a low raking light, gives every printed edge a lit lip and a shadowed lip, as letterpress does;
  - the light travels slowly across the sheet (azimuth animated), so the deboss catches and releases the light;
  - ink is slightly glossy: a narrow specular glint follows the light along the debossed edges, and a soft sheen
    band crosses the black mark once;
  - S8 only: a fine paper-fibre relief (static: the lock is a held frame, measured drift < 0.1 px/frame);
  - a broad, soft light falloff across the sheet (the light has a direction, the page is not evenly lit).
Nothing is added to the composition: no new elements, the logo artwork is unchanged; only light and material.

  python3 letterpress_post.py S8   (frames 655-749 from the Phase 3 masters)
  python3 letterpress_post.py OPEN (frames 0-150)
"""
import os, sys, math
import numpy as np, cv2

ST = "/home/user/video-editing/one_line/stage7"
BASE = f"{ST}/iteration_03/phase3_camera/frames/film_p3"
OUT = f"{ST}/iteration_05_premium/experiments/frames"


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


_FIB = {}


def fibre(h, w, seed=3):
    k = (h, w)
    if k not in _FIB:
        rng = np.random.default_rng(seed)
        n = rng.standard_normal((h, w)).astype(np.float32)
        a = cv2.GaussianBlur(n, (0, 0), 0.9)
        b = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=7.0, sigmaY=1.2)  # fibres
        f = 0.6 * a / a.std() + 0.4 * b / b.std()
        _FIB[k] = f
    return _FIB[k]


def letterpress(img, az_deg, amt, fib=0.0, sheen_u=None, falloff=(0.0, 0.0)):
    """img float32 BGR 0..1.  amt 0..1 blends the whole treatment in."""
    if amt <= 0:
        return img
    h, w = img.shape[:2]
    s = w / 1080.0
    b, g, r = img[..., 0], img[..., 1], img[..., 2]
    lum = 0.114 * b + 0.587 * g + 0.299 * r
    black = np.clip((0.42 - lum) / 0.25, 0, 1)
    red = np.clip((r - g - 0.30) / 0.25, 0, 1)
    ink = np.maximum(black, red)
    m = cv2.GaussianBlur(ink, (0, 0), 1.1 * s)
    H = -cv2.GaussianBlur(m, (0, 0), 2.2 * s) * 4.6           # debossed
    if fib > 0:
        H = H + fib * 0.10 * fibre(h, w) * (1 - m)
    gy, gx = np.gradient(H)
    nz = 1.0 / np.sqrt(gx * gx + gy * gy + 1.0)
    nx, ny = -gx * nz, -gy * nz
    az, el = math.radians(az_deg), math.radians(24.0)
    L = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])
    diff = nx * L[0] + ny * L[1] + nz * L[2]
    flat = L[2]
    shade = (diff - flat) * 1.9                                # relief only (0 on flat paper)
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    spec = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** 90 * m
    out = img * (1 + shade[..., None] * (1 - 0.55 * m[..., None]))
    out = out + (0.55 * spec)[..., None]
    if sheen_u is not None and -0.3 < sheen_u < 1.3:           # a soft sheen band crossing the ink once
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = (xx / w * 0.6 + yy / h * 0.8) - (sheen_u * 1.6 - 0.2)
        band = np.exp(-(d / 0.05) ** 2) * black
        out = out + (0.16 * band)[..., None]
    if falloff[0] > 0:                                          # broad directional light over the sheet
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        u = (xx / w - 0.5) * math.cos(az) + (yy / h - 0.5) * math.sin(az)
        out = out * (1 + falloff[0] * u[..., None] * -1.0)
    return np.clip(img + (out - img) * amt, 0, 1)


def run(which):
    if which == "S8":
        name, fr, = "P4_s8_letterpress", range(655, 750)
    else:
        name, fr = "P5_opening_printed", range(0, 151)
    od = f"{OUT}/{name}"
    os.makedirs(od, exist_ok=True)
    for f in fr:
        t = f / 30.0
        img = cv2.imread(f"{BASE}/{f:05d}.png").astype(np.float32) / 255.0
        if which == "S8":
            amt = smooth((t - 21.98) / 0.45)
            az = 205.0 - 50.0 * smooth((t - 21.98) / 3.0)        # the light swings from upper-left toward the top
            su = (t - 23.25) / 1.1                                 # one sheen pass across the mark, after the slate
            res = letterpress(img, az, amt, fib=0.6, sheen_u=su, falloff=(0.07, 0))
        else:
            amt = 1 - smooth((t - 4.35) / 0.4)                    # leaves before the page lifts at the drop
            az = 215.0 - 25.0 * smooth(t / 4.6)
            res = letterpress(img, az, amt, fib=0.0, sheen_u=None, falloff=(0.06, 0))
        cv2.imwrite(f"{od}/{f:05d}.png", (res * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    print("done", name)


if __name__ == "__main__":
    run(sys.argv[1])
