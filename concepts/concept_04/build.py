"""CONCEPT 04 — ONE TAKE.  The whole commercial is a single unbroken forward camera move.  There are no cuts:
every shot is hidden inside the one before it (a droste dive into the rider's helmet), footage hangs as
panels in a 3D corridor the camera flies through, type is architecture you pass through, and the logo is
scattered in depth so that it only assembles from the final camera position (anamorphic).
Usage: python3 build.py [e1 e2 e3] [--stills]"""
import os, sys, functools
import numpy as np, cv2, skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
import cx
from cx import P, Vec, ease_out, ease_in, smoothstep

HERE = os.path.dirname(os.path.abspath(__file__))
GR = os.path.join(HERE, "graphics")
os.makedirs(GR, exist_ok=True)
VOID = cx.hexc("#050505")
ACID = cx.hexc("#D7FF3A")
WHITE = np.ones(3, np.float32)


def ease_io(u):
    u = float(np.clip(u, 0, 1)); return u * u * (3 - 2 * u)


def grade(img):
    l = (img @ cx.LUMA)[..., None]
    x = np.clip((img - 0.45) * 1.22 + 0.45, 0, 1)
    return np.clip(x * np.array([0.96, 1.0, 1.04], np.float32) + (x - l) * 0.15, 0, 1)


def label(v, s, x, y, size=22, col=ACID, alpha=1.0, anchor=(0, 0), wght=500, rotate=0.0):
    v.text(s, x, y, cx.font(cx.UNB, size, wght), Vec.paint(col, alpha), anchor=anchor, tracking=0.12, rotate=rotate)


# ================================================================== E1  DROSTE DIVE
E1_DUR, E1_S0 = 5.4, cx.SONG_DROP - 1.2      # the drop lands at local 1.2
RATIO = 3.0
CW = 268 * 9 / 16
LEVELS = [  # a, z, start src time, helmet (source-normalised), shot label
    (719.5, 723.6, 720.30, (0.41, 0.24), "720.3"),
    (43.6, 48.0, 45.00, (0.43, 0.20), "45.0"),
    (112.0, 114.6, 112.40, (0.38, 0.12), "112.4"),
    (489.0, 491.0, 489.60, (0.53, 0.30), "489.6"),
    (618.6, 621.6, 619.40, (0.33, 0.28), "619.4"),
    (902.2, 905.6, 903.40, (0.53, 0.25), "903.4"),
    (244.0, 248.6, 244.80, (0.64, 0.34), "244.8"),
    (719.5, 723.6, 721.80, (0.45, 0.30), "721.8"),
]


def level_left(i):
    hx = LEVELS[i][3][0] * 640
    return float(np.clip(hx - CW / 2, 0, 640 - CW))


def portal(i):
    """Centre of level i+1's rectangle, in level-i frame coords (0..1), clamped so it stays inside."""
    hx, hy = LEVELS[i][3]
    u = (hx * 640 - level_left(i)) / CW
    h = 0.5 / RATIO
    return np.array([np.clip(u, h, 1 - h), np.clip(hy, h, 1 - h)])


def depth(t):
    """Continuous dive depth (levels). One level per 2 beats before the drop, one per beat after."""
    drop = 1.2
    if t < drop:
        return t / (2 * cx.BEAT)
    return drop / (2 * cx.BEAT) + (t - drop) / cx.BEAT


def e1(t, ctx):
    d = min(depth(t), len(LEVELS) - 1.001)
    n = int(d); f = d - n
    s = RATIO ** ease_io(f) if False else RATIO ** f     # constant exponential zoom = constant speed
    c = cx.blank(VOID)
    v = Vec()
    # level-n -> screen: x' = z + s (x - z), z = fixed point that carries the portal to the screen centre at f = 1
    cn = portal(n)
    zf = (RATIO * cn - 0.5) / (RATIO - 1)
    chain_off, chain_sc = np.zeros(2), 1.0     # level-k coords -> level-n coords: x_n = off + sc * x_k
    for k in range(n, min(n + 3, len(LEVELS))):
        a, z, st0, _, lab = LEVELS[k]
        st = min(st0 + 0.55 * max(0.0, t - (k - 1) * cx.BEAT), z - 0.05)
        left = level_left(k)
        # source px -> level-k coords -> level-n coords -> screen (normalised) -> px
        A_ = chain_sc * s / CW          # d(screen_norm)/d(src_x)
        bx = zf[0] + s * (chain_off[0] - zf[0]) - A_ * left
        by = zf[1] + s * (chain_off[1] - zf[1])
        By = chain_sc * s / 268
        M = np.array([[A_ * cx.OW, 0, bx * cx.OW], [0, By * cx.OH, by * cx.OH]])
        rgb, m = cx.place(cx.src_u8(a, z, st, smooth=True), M)
        # clip to the level's own 9:16 rectangle
        x0, x1 = bx * cx.OW + A_ * cx.OW * left, bx * cx.OW + A_ * cx.OW * (left + CW)
        y0, y1 = by * cx.OH, by * cx.OH + By * cx.OH * 268
        rm = np.zeros_like(m); rm[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = 1
        m = m * rm
        c[:] = c * (1 - m[..., None]) + grade(rgb) * m[..., None]
        if k > n:   # acid keyline + label riding on each nested frame
            v.rect(x0, y0, x1 - x0, y1 - y0, Vec.paint(ACID, 1, stroke=max(1.0, P(3) * (x1 - x0) / cx.OW + 0.6)))
            sz = 24 * (x1 - x0) / cx.OW * 2.4
            if sz > 5 and (x1 - x0) < 0.8 * cx.OW:
                label(v, f"{k + 1:02d} / SRC {lab}", x0 + P(sz * 0.6), y0 + P(sz * 0.7), sz)
        # next level's placement inside this one
        cp = portal(k)
        chain_off = chain_off + chain_sc * (cp - 0.5 / RATIO)
        chain_sc = chain_sc / RATIO
    # radial speed blur toward the vanishing point, stronger after the drop
    zp = zf * np.array([cx.OW, cx.OH])
    c = cx.zoom_blur(c, 0.012 + 0.022 * (t > 1.2), zf[0], zf[1])
    label(v, "ONE TAKE", P(72), P(80), 22, WHITE, 0.8); label(v, "01 / DIVE", cx.OW - P(72), P(80), 22, WHITE, 0.8, anchor=(1, 0))
    label(v, f"DEPTH {d:4.2f}", P(72), cx.OH - P(110), 22, ACID)
    v.over(c)
    if t >= E1_DUR - 1.0:    # NO CUTS. slams across the last level
        k = ease_out((t - (E1_DUR - 1.0)) / 0.12, 4)
        v2 = Vec()
        f2 = cx.font(cx.UNB, 190, 800)
        v2.text("NO", P(540), P(820), f2, Vec.paint(ACID), anchor=(0.5, 1), tracking=-0.02)
        v2.text("CUTS.", P(540), P(1080), f2, Vec.paint(ACID), anchor=(0.5, 1), tracking=-0.02)
        sc = 1.6 - 0.6 * k
        a = v2.alpha()
        if sc != 1:
            Mz = cv2.getRotationMatrix2D((cx.OW / 2, cx.OH / 2), 0, sc)
            a = cv2.warpAffine(a, Mz, (cx.OW, cx.OH))
        c = c * (1 - a[..., None]) + ACID * a[..., None]
    return c


def e1_sound(path):
    s = cx.Sound(E1_DUR, E1_S0)
    prev = 0
    for i in range(1, 30):
        tt = None
        # times when depth crosses an integer = passing through a frame
        for x in np.arange(0, E1_DUR, 1 / 120):
            if depth(x) >= i:
                tt = x; break
        if tt is None or i >= len(LEVELS):
            break
        s.fx(tt - 0.18, cx.A.whoosh(0.3, seed=400 + i, pan_from=-0.2, pan_to=0.2), -10)
        s.fx(tt, cx.A.sub_impact(0.6, f0=120, f1=50, seed=410 + i), -12)
        s.eng(tt, LEVELS[i][2], 0.5, -15)
    s.fx(0.0, cx.A.riser(1.2, seed=420), -14)
    s.fx(E1_DUR - 1.0, cx.A.sub_impact(1.0), -4)
    def prep(m):
        m.lowpass_window("music", 0.0, 1.2, f=500, xf=0.04)
    return s.write(path, prep=prep)


# ================================================================== 3D helpers
F_PX = None


def proj(Pw, cam, f):
    X, Y, Z = Pw[..., 0] - cam[0], Pw[..., 1] - cam[1], Pw[..., 2] - cam[2]
    return np.stack([cx.OW / 2 + f * X / Z, cx.OH / 2 + f * Y / Z], -1), Z


@functools.lru_cache(maxsize=600)
def tex(a, z, tq):
    img = np.ascontiguousarray(cx.src_u8(a, z, tq))
    up = cx.upres(img, 2.0)
    return np.ascontiguousarray(up)


def draw_panel(c, corners3d, img_u8, cam, f, near=0.25, fog=14.0, glow=None):
    """Perspective-warp a footage frame onto a 3D quad (corners: TL, TR, BR, BL along u = image x),
    clipping against the near plane by cropping the image in u."""
    P3 = np.array(corners3d, np.float64)
    zs = P3[:, 2] - cam[2]
    # u runs TL->TR (and BL->BR); clip in u where the edge passes the near plane
    u0, u1 = 0.0, 1.0
    zl, zr = (zs[0] + zs[3]) / 2, (zs[1] + zs[2]) / 2
    if zl < near and zr < near:
        return
    if zl < near:
        u0 = (near - zl) / (zr - zl)
    if zr < near:
        u1 = (near - zl) / (zr - zl)
    TL = P3[0] + (P3[1] - P3[0]) * u0; TR = P3[0] + (P3[1] - P3[0]) * u1
    BL = P3[3] + (P3[2] - P3[3]) * u0; BR = P3[3] + (P3[2] - P3[3]) * u1
    q, Z = proj(np.array([TL, TR, BR, BL]), cam, f)
    if (np.abs(q) > 1e5).any():
        return
    h, w = img_u8.shape[:2]
    src = np.float32([[u0 * w, 0], [u1 * w, 0], [u1 * w, h], [u0 * w, h]])
    H = cv2.getPerspectiveTransform(src, np.float32(q))
    rgb = cv2.warpPerspective(img_u8, H, (cx.OW, cx.OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
    m = cv2.warpPerspective(np.ones((h, w), np.float32), H, (cx.OW, cx.OH), flags=cv2.INTER_LINEAR)
    dist = float(np.mean(Z))
    fade = float(np.exp(-dist / fog))
    c[:] = c * (1 - m[..., None]) + grade(rgb) * fade * m[..., None]
    if glow is not None:
        v = Vec(); v.poly(q, Vec.paint(glow, 0.9 * fade, stroke=max(1.0, P(3))), close=True); v.over(c)


# ================================================================== E2  CORRIDOR + TYPE GATE
E2_DUR, E2_S0 = 4.6, cx.B(16) - 0.3
def kb(k):
    return 0.3 + cx.BEAT * k


SHOTS2 = [(447.0, 448.4, 447.2), (510.0, 511.0, 510.1), (649.6, 651.0, 650.0), (754.0, 755.4, 754.2), (856.0, 857.0, 856.2),
          (886.0, 887.0, 886.3), (630.8, 633.6, 631.2), (666.0, 668.4, 666.5), (101.4, 103.2, 101.8), (279.2, 281.6, 280.0)]
SHOTS2B = [(855.6, 856.85, 855.7), (720.0, 723.4, 720.6), (244.0, 246.8, 244.4), (489.0, 491.0, 489.4), (753.7, 755.0, 753.8)]
PH, PL, GAP = 2.2, 2.2 * 640 / 268, 1.2


def cam_z(t):
    """Forward travel: base speed plus a surge on every beat (the music pushes the camera)."""
    base = 7.5 * t
    surge = sum(1.6 * ease_out(min(max((t - kb(k)) / 0.35, 0), 1), 2) for k in range(0, 9) if t > kb(k))
    return base + surge


GATE_Z = 30.0


def e2(t, ctx):
    c = cx.blank(VOID)
    f = cx.OW * 0.95
    cz = cam_z(t)
    # camera drifts to line up with the counter of the A in FASTER as the gate approaches
    gate_k = smoothstep(GATE_Z - 22, GATE_Z - 3, cz) * (1 - smoothstep(GATE_Z, GATE_Z + 9, cz))
    after = cz > GATE_Z
    cam = np.array([0.0 + gate_k * A_COUNTER[0], 0.0 + gate_k * A_COUNTER[1], cz])
    half_w, half_h = 2.0, 3.6
    # panels on both walls, ceiling and floor, recycling along z
    seg = PL + GAP
    i0 = int((cz - 2) // seg)
    for i in range(i0, i0 + 6):
        z0 = i * seg; z1 = z0 + PL
        for side, (sx, sy) in enumerate([(-1, 0), (1, 0), (0, -1), (0, 1)]):
            pool = SHOTS2B if after and i * seg > GATE_Z else SHOTS2
            sh = pool[(i * 4 + side * 3) % len(pool)]
            st = sh[2] + ((t * 0.8) % (sh[1] - sh[2] - 0.05))
            img = tex(sh[0], sh[1], round(st * 24) / 24)
            yy = (side - 0.5) * 0.0
            if sx:   # walls: image x along z, image y along world y
                x = sx * half_w
                yc = 0.35 * (1 if i % 2 else -1)
                if sx < 0:
                    quad = [(x, yc - PH / 2, z1), (x, yc - PH / 2, z0), (x, yc + PH / 2, z0), (x, yc + PH / 2, z1)]
                    quad = [quad[1], quad[0], quad[3], quad[2]] if False else [(x, yc - PH / 2, z0), (x, yc - PH / 2, z1), (x, yc + PH / 2, z1), (x, yc + PH / 2, z0)]
                else:
                    quad = [(x, yc - PH / 2, z0), (x, yc - PH / 2, z1), (x, yc + PH / 2, z1), (x, yc + PH / 2, z0)]
            else:    # ceiling / floor: image x along z, image y along world x
                y = sy * half_h
                quad = [(-PH / 2 * 0.9, y, z0), (-PH / 2 * 0.9, y, z1), (PH / 2 * 0.9, y, z1), (PH / 2 * 0.9, y, z0)]
                if (i + side) % 2:
                    continue
            gl = ACID if (after and i * seg > GATE_Z) or (i + side) % 5 == 0 else None
            draw_panel(c, quad, img, cam, f, glow=gl)
    # the type gate: FASTER as a wall of letters at GATE_Z; the camera passes through the A's counter
    dz = GATE_Z - cz
    if dz > 0.15:
        sc = f / dz
        v = Vec()
        fnt = cx.font(cx.UNB, 100, 800)
        size_world = 2.6
        px_size = size_world * sc
        fs = skia.Font(cx.face(cx.UNB, 800), px_size)
        w_txt = fs.measureText("FASTER")
        ox = cx.OW / 2 + (GATE_X0 - cam[0]) * sc
        oy = cx.OH / 2 + (0 - cam[1]) * sc
        v.c.drawString("FASTER", float(ox), float(oy + px_size * 0.36), fs, Vec.paint(WHITE, min(1.0, 3.0 / dz + 0.3)))
        v.over(c)
    c = cx.zoom_blur(c, 0.03 + 0.05 * smoothstep(GATE_Z - 6, GATE_Z, cz) * (1 - smoothstep(GATE_Z, GATE_Z + 6, cz)), 0.5, 0.5)
    v = Vec()
    label(v, "ONE TAKE", P(72), P(80), 22, WHITE, 0.8); label(v, "02 / CORRIDOR", cx.OW - P(72), P(80), 22, WHITE, 0.8, anchor=(1, 0))
    label(v, f"Z {cz:05.1f} M", P(72), cx.OH - P(110), 22, ACID)
    v.over(c)
    if dz <= 0.15:   # through the gate: the next world, flash of acid
        k = (t - T_GATE) * 6
        c = c * (1 - np.clip(1 - k, 0, 1)) + ACID * np.clip(1 - k, 0, 1)
    return c


# where the A's counter is, in world units relative to the word's left edge
def _a_counter():
    fs = skia.Font(cx.face(cx.UNB, 800), 100)
    w_all = fs.measureText("FASTER"); w_f = fs.measureText("F"); w_a = fs.measureText("A")
    x0 = -w_all / 2 / 100 * 2.6                     # word centred on x=0 (world units at size 2.6)
    ax = x0 + (w_f + w_a * 0.5) / 100 * 2.6
    return x0, np.array([ax, 2.6 * 0.12])


GATE_X0, A_COUNTER = _a_counter()
T_GATE = next(x for x in np.arange(0, 10, 1 / 300) if cam_z(x) >= GATE_Z - 0.15)


def e2_sound(path):
    s = cx.Sound(E2_DUR, E2_S0)
    seg = PL + GAP
    for i in range(1, 40):
        zz = i * seg
        tt = next((x for x in np.arange(0, E2_DUR, 1 / 200) if cam_z(x) >= zz), None)
        if tt is None:
            break
        s.fx(tt - 0.12, cx.A.whoosh(0.28, seed=500 + i, pan_from=(-0.9 if i % 2 else 0.9), pan_to=(0.9 if i % 2 else -0.9)), -16)
    for k in range(0, 9):
        s.fx(kb(k), cx.A.sub_impact(0.5, f0=90, f1=45, seed=520 + k), -15)
    s.fx(T_GATE - 0.9, cx.A.riser(0.9, seed=530), -10)
    s.fx(T_GATE, cx.A.sub_impact(1.4, seed=531), -3)
    s.eng(0.0, 447.2, 1.2, -14); s.eng(T_GATE, 650.0, 1.0, -8)
    return s.write(path)


# ================================================================== E3  ANAMORPHIC LOGO
E3_DUR, E3_S0 = 4.8, 33.724 - 3.0
SLAM = 3.0
LOGO_W = 900


@functools.lru_cache(maxsize=1)
def logo_pieces():
    """Logo split into depth pieces: the four shards and the wordmark cut into 4 vertical slices. Each piece is
    a (mask crop, x, y) in final-screen px of the assembled logo."""
    L = cx.G.logo_layer(int(P(LOGO_W)))
    lh, lw = L["W"].shape
    ox, oy = (cx.OW - lw) / 2, P(940) - lh / 2
    pieces = []
    for k in "ABCD":
        m = L[k].astype(np.float32)
        ys, xs = np.where(m > 0.02)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        pieces.append((k, m[y0:y1, x0:x1], ox + x0, oy + y0))
    W_ = L["W"].astype(np.float32)
    ys, xs = np.where(W_ > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    cuts = np.linspace(x0, x1, 5).astype(int)
    for j in range(4):
        pieces.append((f"W{j}", W_[y0:y1, cuts[j]:cuts[j + 1]], ox + cuts[j], oy + y0))
    return pieces


DEPTHS = {"A": 6.0, "B": 3.2, "C": 9.0, "D": 4.4, "W0": 2.6, "W1": 7.5, "W2": 3.8, "W3": 5.4}


def e3(t, ctx):
    c = cx.blank(VOID)
    f = cx.OW * 0.95
    # camera: arrives along a curved path, ending exactly at the origin at the slam
    u = np.clip(t / SLAM, 0, 1)
    k = 1 - ease_out(u, 3)
    cam = np.array([6.5 * k * np.cos(u * 2.2), -4.0 * k, -5.0 * k])
    # 1) footage panels streaming past on the way in (fading out as the logo forms)
    if t < SLAM:
        fade = 1 - smoothstep(SLAM - 1.4, SLAM - 0.5, t)
        if fade > 0:
            tmp = cx.blank(VOID)
            for i, sh in enumerate(SHOTS2[:6]):
                zc = 14 - i * 3.2 + t * 3.0
                x = (-3.0 if i % 2 else 3.0)
                quad = [(x - 1.6, -0.7 + (i % 3) * 0.6, zc), (x + 1.6, -0.7 + (i % 3) * 0.6, zc),
                        (x + 1.6, 0.65 + (i % 3) * 0.6, zc), (x - 1.6, 0.65 + (i % 3) * 0.6, zc)]
                draw_panel(tmp, quad, tex(sh[0], sh[1], round((sh[2] + t * 0.6) * 24) / 24), cam, f, fog=12)
            c = c * (1 - fade) + tmp * fade
    # 2) the logo pieces, each a billboard at its own depth, sized so they align only from the final camera
    v = Vec()
    for (name, m, sx, sy) in logo_pieces():
        Zp = DEPTHS[name]
        # world position: back-projected from the assembled screen position through the final camera (origin)
        Xw = (sx - cx.OW / 2) * Zp / f; Yw = (sy - cx.OH / 2) * Zp / f
        dz = Zp - cam[2]
        sc = (Zp / dz)                    # relative scale vs. the final view
        px = cx.OW / 2 + f * (Xw - cam[0]) / dz
        py = cx.OH / 2 + f * (Yw - cam[1]) / dz
        # look-at: the camera pans to keep the logo's mid-depth plane centred, so the parallax shows as misalignment
        px += f * cam[0] / (5.5 - cam[2]); py += f * cam[1] / (5.5 - cam[2])
        mm = cv2.resize(m, (max(1, int(m.shape[1] * sc)), max(1, int(m.shape[0] * sc))), interpolation=cv2.INTER_LINEAR)
        col = cx.RED if name.startswith("W") else WHITE
        locked = t >= SLAM
        col = col if locked else (col * 0.75 + ACID * 0.25)
        fog = 1.0 if locked else float(np.clip(1.3 - dz / 12, 0.25, 1))
        cx.paste(c, np.ones((*mm.shape, 3), np.float32) * col, px, py, mm, fog)
        if not locked:  # acid wire edge on every piece while it is still in depth
            edge = np.clip(mm - cv2.erode(mm, np.ones((3, 3), np.uint8)), 0, 1)
            cx.paste(c, np.ones((*mm.shape, 3), np.float32) * ACID, px, py, edge, 0.9 * fog)
    if t >= SLAM:   # lock: acid flash and two framing rules
        u2 = t - SLAM
        fl = np.clip(1 - u2 * 8, 0, 1)
        c = c * (1 - fl * 0.6) + ACID * fl * 0.6
        pr = ease_out(u2 / 0.25, 4)
        v.rect(P(90), P(700), (cx.OW - P(180)) * pr, max(1.0, P(3)), Vec.paint(ACID))
        v.rect(cx.OW - P(90) - (cx.OW - P(180)) * pr, P(1200), (cx.OW - P(180)) * pr, max(1.0, P(3)), Vec.paint(ACID))
        label(v, "ONE TAKE — 0 CUTS", P(90), P(1240), 22, ACID, 0.9 * pr)
    label(v, "ONE TAKE", P(72), P(80), 22, WHITE, 0.8); label(v, "03 / ALIGN", cx.OW - P(72), P(80), 22, WHITE, 0.8, anchor=(1, 0))
    v.over(c)
    return c


def e3_sound(path):
    s = cx.Sound(E3_DUR, E3_S0)
    for i in range(6):
        s.fx(0.2 + i * 0.35, cx.A.whoosh(0.3, seed=600 + i, pan_from=(-0.8 if i % 2 else 0.8), pan_to=0), -16)
    s.fx(SLAM - 1.4, cx.A.riser(1.4, seed=610), -9)
    s.fx(SLAM, cx.A.sub_impact(1.8, seed=611), -2)
    s.fx(SLAM, cx.A.ping(1.2, f=1975, seed=612), -14)
    def prep(m):
        m.cut_after("music", SLAM)
    return s.write(path, prep=prep)


EXPS = {"e1": (e1, E1_DUR, e1_sound, "C04_E1_droste_dive"),
        "e2": (e2, E2_DUR, e2_sound, "C04_E2_corridor_gate"),
        "e3": (e3, E3_DUR, e3_sound, "C04_E3_anamorphic_logo")}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args or list(EXPS):
        fn, dur, snd, out = EXPS[name]
        if "--stills" in sys.argv:
            print(cx.stills(fn, np.linspace(0.2, dur - 0.05, 12), os.path.join(GR, f"{out}_stills.jpg"), cols=6))
            continue
        wav = os.path.join(GR, f"{out}.wav")
        print(name, "audio", snd(wav))
        cx.render(fn, dur, os.path.join(HERE, f"{out}.mp4"), wav, grain_amt=0.03)
