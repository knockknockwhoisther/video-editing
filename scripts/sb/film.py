"""The film: "#6: FROM THE GRID". frame(t, ctx) renders reel time t (seconds).
Section numbers match analysis/edit_decision_list.md."""
import functools
import numpy as np, cv2
from .core import (Clip, cover, paste, grade_mono, grade_heat, grade_steel, invert, bloom, dir_blur, zoom_blur,
                   halftone, film_burn, smoothstep, ease_out, ease_in, edsr, RED, LUMA, W, H, FPS)
from . import gfx

# ------------------------------------------------------------ music grid
DROP, BEAT = 1.221, 0.6105
BAR = 4 * BEAT


def b(k):
    """Reel time of beat k (k=0 is the drop)."""
    return DROP + BEAT * k


# ------------------------------------------------------------ helpers
WHITE = np.array([1, 1, 1], np.float32)
BLACK = np.zeros(3, np.float32)
_clips = {}


def clip(a, z, smooth=False):
    k = (a, z, smooth)
    if k not in _clips:
        _clips[k] = Clip(a, z, smooth)
    return _clips[k]


def lin(u, a, z):
    return a + (z - a) * u


def blank(ctx, col=BLACK):
    c = np.empty((ctx.h, ctx.w, 3), np.float32)
    c[:] = col
    return c


@functools.lru_cache(maxsize=4096)
def _detail_centre(a, z, smooth, src_t_q):
    f = clip(a, z, smooth).frame(src_t_q)
    g = cv2.cvtColor(cv2.resize(f, (192, 80), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY).astype(np.float32)
    lap = cv2.GaussianBlur(np.abs(cv2.Laplacian(g, cv2.CV_32F)), (0, 0), 3)
    col = lap.sum(0); win = 46
    cs = np.convolve(col, np.ones(win), "valid")
    x = int(np.argmax(cs)) + win / 2
    rows = lap[:, max(0, int(x - win / 2)):int(x + win / 2)].sum(1)
    y = float((rows * np.arange(len(rows))).sum() / (rows.sum() + 1e-6))
    return x / 192, y / 80


def track(c, src_t, keys=None):
    """Subject centre (cx, cy) in source-normalised coords: manual keyframes if given, else
    detail-map tracking averaged over +-0.2 s for stability."""
    if keys:
        ts = sorted(keys)
        if src_t <= ts[0]:
            return keys[ts[0]]
        if src_t >= ts[-1]:
            return keys[ts[-1]]
        for t0, t1 in zip(ts, ts[1:]):
            if t0 <= src_t <= t1:
                u = (src_t - t0) / (t1 - t0)
                (x0, y0), (x1, y1) = keys[t0], keys[t1]
                return lin(u, x0, x1), lin(u, y0, y1)
    pts = [_detail_centre(c.t_in, c.t_out, c.fps != 24, round(min(max(src_t + d, c.t_in), c.t_out) * 12) / 12)
           for d in (-0.2, -0.1, 0, 0.1, 0.2)]
    return float(np.mean([p[0] for p in pts])), float(np.mean([p[1] for p in pts]))


def shot(ctx, a, z, src_t, grade="heat", keys=None, zoom=1.0, box=None, cxy=None, smooth=False, angle=0.0):
    """Footage frame covered into box (x, y, w, h in final px) or full frame. Returns (img, cx, cy)."""
    c = clip(a, z, smooth)
    img = c.frame(src_t)
    cx, cy = cxy if cxy else track(c, src_t, keys)
    bw, bh = (ctx.w, ctx.h) if box is None else (int(ctx.px(box[2])), int(ctx.px(box[3])))
    out = cover(img, bw, bh, cx, cy, zoom, angle=angle)
    if grade == "heat":
        out = grade_heat(out)
    elif grade == "mono":
        out = grade_mono(out)
    elif grade == "mono_red":
        out = grade_mono(out, keep="red")
    elif grade == "mono_flame":
        out = grade_mono(out, keep="flame")
    elif grade == "steel":
        out = grade_steel(out)
    return out, cx, cy


def to_box(ctx, cx, cy, img_src_wh, box, zoom=1.0):
    """Map a source-normalised point to final-frame px inside a covered box (for graphics on subjects)."""
    sw, sh = img_src_wh
    bx, by, bw, bh = box
    s = max(bw / sw, bh / sh) * zoom
    half_w, half_h = bw / (2 * s), bh / (2 * s)
    ccx = min(max(cx * sw, half_w), sw - half_w)
    ccy = min(max(cy * sh, half_h), sh - half_h)
    return bx + bw / 2 + (cx * sw - ccx) * s, by + bh / 2 + (cy * sh - ccy) * s


def text_on(ctx, canvas, text, size, x, y, color, angle=0.0, tracking=0.02, anchor=(0.5, 0.5), opacity=1.0,
            font="anton", scale=1.0):
    m = gfx.text_mask(text, int(size * ctx.s), font, tracking)
    pm = gfx.place_mask((ctx.h, ctx.w), m, ctx.px(x), ctx.py(y) if hasattr(ctx, "py") else ctx.px(y), scale, angle, anchor)
    gfx.fill(canvas, pm, color, opacity)
    return pm


def full_mask(ctx, m):
    return m


# ============================================================ 1. TENSION (0 – 1.221)
def s1_tension(t, ctx):
    f = ctx.frame
    seq = [  # (first frame, last frame inclusive, kind, src, cx, cy, zoom)
        (0, 4, "grid", 269.90, 0.53, 0.60, 1.6),
        (5, 8, "hands", 150.00, 0.47, 0.55, 1.15),
        (9, 13, "flag", 263.80, 0.17, 0.38, 1.0),
        (14, 17, "void", None, 0, 0, 0),
        (18, 22, "grid", 270.20, 0.53, 0.58, 2.1),
        (23, 26, "hands", 150.40, 0.47, 0.55, 1.35),
        (27, 31, "flag", 264.10, 0.18, 0.40, 1.2),
        (32, 36, "flame", 449.70, 0.43, 0.36, 1.35),
    ]
    for f0, f1, kind, st, cx, cy, z in seq:
        if f0 <= f <= f1:
            if kind == "void":
                c = blank(ctx)
                # tiny mono mark in the void: the protagonist's number, nothing else
                text_on(ctx, c, "#6", 34, W / 2, H / 2, WHITE * 0.85, font="mono", tracking=0.1)
                return c
            local = (f - f0) / FPS
            src_t = st + (local if kind != "flame" else 0.0)  # flame is a single held frame
            g = {"grid": "mono", "hands": "mono", "flag": "mono_red", "flame": "mono_flame"}[kind]
            img, _, _ = shot(ctx, st - 0.3, st + 0.6, src_t, g, cxy=(cx, cy), zoom=z)
            if kind == "flame" and f == 36:
                img = bloom(img, 0.35)
            return img
    return blank(ctx)


# ============================================================ 2. HOOK: FULL THROTTLE (1.221 – 3.663)
@functools.lru_cache(maxsize=8)
def _type_full_throttle(s):
    """Layout of the FULL / THROTTLE type panel (masks in final px * s)."""
    wF = gfx.text_mask("FULL", 400, "anton", 0.0)
    wT = gfx.text_mask("THROTTLE", 400, "anton", 0.0)
    return wF, wT


def s2_hook(t, ctx):
    u = t - b(0)
    a, z = 279.40, 281.00
    if t < b(2):  # 2.1 + 2.2 type panel with footage inside the letters
        # time ramp: slow (anticipation) -> fast (launch)
        k = u / (b(2) - b(0))
        src_t = a + (z - a) * (0.35 * k + 0.65 * k ** 2.2)
        foot, _, _ = shot(ctx, 279.0, 281.8, src_t, "heat", cxy=(0.47, 0.66), zoom=1.5 + 0.15 * k)
        c = blank(ctx)
        wF, wT = _type_full_throttle(ctx.s)
        # middle: the whole 2.39 frame of the launch in a full-width band, opening from a line
        pb = ease_out(u / 0.16, 3)
        band, _, _ = shot(ctx, 279.0, 281.8, src_t, "heat", box=(0, 0, BAND[2], BAND[3]))
        bh = max(2, BAND[3] * pb)
        crop = band[int(ctx.px((BAND[3] - bh) / 2)):int(ctx.px((BAND[3] + bh) / 2))]
        paste(c, crop, 0, int(ctx.px(BAND[1] + (BAND[3] - bh) / 2)))
        # FULL: fills the width at the top, letters cut out of the close-up of the same launch
        pF = ease_out(u / 0.2, 4)
        scF = (1180 * ctx.s) / wF.shape[1] * (1.12 - 0.12 * pF)
        mF = gfx.place_mask((ctx.h, ctx.w), wF, ctx.w / 2, ctx.px(FT_Y[0]), scF, 0, (0.5, 0.5))
        mask = mF
        if t >= b(1):
            v = t - b(1)
            pT = ease_out(v / 0.18, 4)
            # THROTTLE slides in along the logo slant axis
            dx = (1 - pT) * 900 * np.cos(np.radians(gfx.SLANT))
            dy = (1 - pT) * 900 * np.sin(np.radians(gfx.SLANT))
            scT = (1010 * ctx.s) / wT.shape[1]
            mT = gfx.place_mask((ctx.h, ctx.w), wT, ctx.w / 2 + ctx.px(dx), ctx.px(FT_Y[1] + dy), scT, 0, (0.5, 0.5))
            mask = np.maximum(mask, mT)
        c = c * (1 - mask[..., None]) + foot * mask[..., None]
        # red under-shard: a thin parallelogram running along the slant under THROTTLE
        if t >= b(1):
            pr = ease_out((t - b(1)) / 0.3, 3)
            sh = gfx.poly_mask(ctx.w, ctx.h, [(x * ctx.s, y * ctx.s) for x, y in
                                               gfx.shard_pts(-200 + 740 * pr, FT_Y[1] + 215, 900, 22)])
            gfx.fill(c, sh, RED)
        if f_in(ctx, 37, 38):
            c = invert(c)  # 2.1: two-frame negative of the poster on the drop
        return c
    if t < b(3):  # 2.3 zoom-through the stem of the L into full-frame footage
        v = (t - b(2)) / BEAT
        src_t = 281.00 + 0.6 * v
        foot, _, _ = shot(ctx, 279.0, 281.8, src_t, "heat", cxy=(0.5, 0.55))
        wF, wT = _type_full_throttle(ctx.s)
        grow = np.exp(v * 4.2)
        scF = (1180 * ctx.s) / wF.shape[1] * grow
        # anchor on the stem of the final L (normalised x within FULL ~0.87, y ~0.45)
        # the stem of the final L sits at x ~0.865 of FULL's width
        ax = ctx.w / 2 + 0.365 * 1180 * ctx.s
        ay = ctx.px(FT_Y[0])
        mF = gfx.place_mask((ctx.h, ctx.w), wF, ax, ay, scF, 0, (0.865, 0.45))
        scT = (1010 * ctx.s) / wT.shape[1] * grow
        mT = gfx.place_mask((ctx.h, ctx.w), wT, ax + (ctx.w / 2 - ax) * grow, ay + (ctx.px(FT_Y[1]) - ay) * grow,
                            scT, 0, (0.5, 0.5))
        y0 = int(np.clip(ay + (ctx.px(BAND[1]) - ay) * grow, 0, ctx.h)); y1 = int(np.clip(ay + (ctx.px(BAND[1] + BAND[3]) - ay) * grow, 0, ctx.h))
        mask = np.clip(np.maximum(mF, mT) + smoothstep(0.45, 0.75, v), 0, 1)
        foot = zoom_blur(foot, 0.22 * (1 - v), 0.865, FT_Y[0] / H)
        c = blank(ctx)
        if y1 > y0:  # the band rushes off-frame with the type
            band, _, _ = shot(ctx, 279.0, 281.8, src_t, "heat", box=(0, 0, BAND[2], BAND[3]))
            band = cv2.resize(band, (ctx.w, y1 - y0))
            c[y0:y1] = band
        c = c * (1 - mask[..., None]) + foot * mask[..., None]
        return c
    # 2.4 frame-filling fly-by with extra directional blur
    v = (t - b(3)) / BEAT
    img, _, _ = shot(ctx, 447.0, 448.6, 447.30 + 0.9 * v, "heat", cxy=(0.5, 0.6), zoom=1.0)
    return dir_blur(img, 8, ctx.px(46))


FT_Y = (380, 1545)  # vertical centres of FULL and THROTTLE


def f_in(ctx, f0, f1):
    return f0 <= ctx.frame <= f1


# ============================================================ 3. BUILD: CONTROL (3.663 – 8.547)
SRC_WH = (640, 268)
BAND = (0, 734, 1080, 452)  # full-width band showing the whole 2.39:1 frame


def s3_build(t, ctx):
    if t < b(6):  # 3.1 band + vertical CONTROL behind + tracking brackets
        u = t - b(4)
        k = u / (b(6) - b(4))
        src_t = 244.40 + 2.4 * k
        c = blank(ctx)
        # CONTROL: vertical, red, running off the left edge, sliding slowly upward
        text_on(ctx, c, "CONTROL", 520, 170, 960 - 140 * k, RED, angle=90, tracking=0.0)
        # band reveal from a 2px line
        p = ease_out(u / 0.13, 3)
        bh = max(2, BAND[3] * p)
        band, cx, cy = shot(ctx, 243.8, 249.0, src_t, "heat", box=(0, 0, BAND[2], BAND[3]))
        y0 = BAND[1] + (BAND[3] - bh) / 2
        crop = band[int(ctx.px((BAND[3] - bh) / 2)):int(ctx.px((BAND[3] + bh) / 2))]
        paste(c, crop, 0, int(ctx.px(y0)))
        if p > 0.95:
            # brackets around #6 (tracked)
            px_, py_ = to_box(ctx, cx, cy, SRC_WH, BAND)
            r = 150 - 25 * k
            bm = gfx.brackets_mask((ctx.h, ctx.w), ctx.px(px_ - r), ctx.px(py_ - r * 0.8), ctx.px(px_ + r),
                                   ctx.px(py_ + r * 0.8), ctx.px(34), ctx.px(4))
            gfx.fill(c, bm, WHITE, 0.95)
            text_on(ctx, c, "#6", 30, px_ + r + 14, py_ - r * 0.8, WHITE, font="mono", anchor=(0, 0))
        return c
    if t < b(7):  # 3.2 exhaust flame: play, freeze on the peak, bloom
        f = ctx.frame - round(b(6) * FPS)
        if f < 10:
            src_t = 449.45 + 0.025 * f
        elif f < 14:
            src_t = 449.70
        else:
            src_t = 449.70 + 0.03 * (f - 14)
        img, _, _ = shot(ctx, 449.0, 450.4, src_t, "heat", cxy=(0.44, 0.42), zoom=1.15)
        if f == 14:
            img = bloom(img, 0.9)
        elif 10 <= f < 14:
            img = bloom(img, 0.06)
        return img
    if t < b(8):  # 3.3 #6 very close lean, tracked
        v = (t - b(7)) / BEAT
        img, _, _ = shot(ctx, 489.0, 491.0, 489.60 + 0.75 * v, "heat", keys={489.6: (0.62, 0.5), 490.35: (0.70, 0.5)})
        return img
    if t < b(10):  # 3.4 shard zig-zag: three panels of the same shot, offset in time and scale
        u = t - b(8)
        k = u / (2 * BEAT)
        c = blank(ctx)
        panels = [  # centre x, centre y, width, height, zoom, time offset (s), arrival time
            (560, 960, 1000, 600, 1.0, 0.0, b(8)),
            (420, 370, 900, 520, 1.6, -0.083, b(8) + BEAT / 2),
            (700, 1550, 900, 520, 2.3, -0.167, b(9)),
        ]
        ux, uy = np.cos(np.radians(gfx.SLANT)), np.sin(np.radians(gfx.SLANT))
        for (pcx, pcy, pw, ph, zz, off, arr) in panels:
            if t < arr:
                continue
            pa = ease_out((t - arr) / 0.16, 4)
            d = (1 - pa) * 1300
            ccx, ccy = pcx - ux * d, pcy - uy * d
            pts = gfx.shard_pts(ccx, ccy, pw, ph)
            bb = (int(min(p[0] for p in pts)), int(ccy - ph / 2), int(pw + ph / np.tan(np.radians(gfx.SLANT))) + 2, int(ph))
            src_t = 631.0 + 2.4 * k + off
            img, _, _ = shot(ctx, 630.4, 634.0, src_t, "heat", box=bb, zoom=zz)
            m = gfx.poly_mask(img.shape[1], img.shape[0], [((x - bb[0]) * ctx.s, (y - bb[1]) * ctx.s) for x, y in pts])
            paste(c, img, int(bb[0] * ctx.s), int(bb[1] * ctx.s), m)
            # a red rule shadowing the right-hand slanted edge, a white one the left; drawn on as it lands
            (x0_, y0_), (x1_, y1_), (x2_, y2_), (x3_, y3_) = pts
            for (ea, eb), gap, col in (((pts[1], pts[2]), 26, RED), ((pts[0], pts[3]), -26, WHITE)):
                L = pa
                xa, ya = ea[0] + gap, ea[1]
                xb, yb = xa + (eb[0] - ea[0]) * L, ya + (eb[1] - ea[1]) * L
                lm = gfx.line_mask((ctx.h, ctx.w), (ctx.px(xa), ctx.px(ya)), (ctx.px(xb), ctx.px(yb)), ctx.px(6))
                gfx.fill(c, lm, col, 0.95)
        return c
    if t < b(11):  # 3.5 knee-down close-up
        v = (t - b(10)) / BEAT
        img, _, _ = shot(ctx, 619.0, 621.0, 619.40 + 1.0 * v, "heat")
        return img
    # 3.6 frame-filling side fly-by
    v = (t - b(11)) / BEAT
    img, _, _ = shot(ctx, 649.6, 651.0, 650.00 + 0.6 * v, "heat", cxy=(0.5, 0.6))
    return dir_blur(img, 0, ctx.px(40))


# ============================================================ 4. EXPERIMENTAL: PRECISION (8.547 – 13.431)
TRI_GAP = 12
TRI_H = (H - 2 * TRI_GAP) / 3


def _tri_band(ctx, i):
    y = i * (TRI_H + TRI_GAP)
    return (0, y, W, TRI_H)


def s4_experimental(t, ctx):
    if t < b(16):  # 4.1 rain triptych, polyrhythmic re-cutting
        c = blank(ctx)
        u = t - b(12)
        # top: re-cut every 2 beats
        top_k = int(u // (2 * BEAT)); top_t = [101.50, 102.40][min(top_k, 1)] + (u - top_k * 2 * BEAT)
        # middle: every beat (jump cuts forward in the same shot)
        mid_k = int(u // BEAT); mid_t = 112.40 + 1.0 * mid_k + (u - mid_k * BEAT)
        # bottom: on the off-beats
        offs = [BEAT / 2 + j * BEAT for j in range(4)]
        passed = [o for o in offs if o <= u]
        bot_t = 128.00 + 0.8 * len(passed) + (u - (passed[-1] if passed else 0.0))
        specs = [(101.0, 103.6, top_t), (112.0, 117.0, mid_t), (127.6, 131.6, bot_t)]
        flashes = {1: (b(13) - BEAT / 2, 2), 2: (b(14) + BEAT / 2, 2), 0: (b(15), 2)}
        for i, (a, z, st) in enumerate(specs):
            bx = _tri_band(ctx, i)
            img, _, _ = shot(ctx, a, z, st, "steel", box=bx)
            ft, nf = flashes[i]
            if 0 <= (t - ft) * FPS < nf:
                img = invert(img)
            paste(c, img, 0, int(ctx.px(bx[1])))
        # PRE / CI / SION: one syllable per band, stepping right along the slant, difference blend
        syl = [("PRE", b(14)), ("CI", b(14) + BEAT / 2), ("SION", b(15))]
        for i, (s_, ts) in enumerate(syl):
            if t < ts:
                continue
            p = ease_out((t - ts) / 0.14, 4)
            bx = _tri_band(ctx, i)
            x = 70 + i * 120
            m = gfx.text_mask(s_, int(430 * ctx.s), "anton", 0.04 + 0.05 * (1 - p))
            pm = gfx.place_mask((ctx.h, ctx.w), m, ctx.px(x - 60 * (1 - p)), ctx.px(bx[1] + TRI_H / 2), 1.0, 0, (0, 0.5))
            gfx.fill(c, pm, WHITE)
        if 0 <= (t - b(12)) * FPS < 2:
            c = invert(c)
        return c
    if t < b(18):  # 4.2 battle with echo trails + background duplicate
        u = t - b(16)
        k = u / (2 * BEAT)
        src_t = 44.40 + 2.8 * k
        keys = {44.4: (0.40, 0.48), 45.4: (0.44, 0.47), 46.4: (0.47, 0.46), 47.2: (0.45, 0.45)}
        c = blank(ctx)
        # time-echo stack: the same band repeated above and below, 0.25 s / 0.5 s late, in mono
        for dy, lag, lvl in ((-BAND[3] - 10, 0.25, 0.55), (BAND[3] + 10, 0.50, 0.38)):
            eb, _, _ = shot(ctx, 43.6, 48.0, max(43.7, src_t - lag), "mono", box=(0, 0, BAND[2], BAND[3]), keys=keys)
            paste(c, eb * lvl, 0, int(ctx.px(BAND[1] + dy)))
        band, cx, cy = shot(ctx, 43.6, 48.0, src_t, "heat", box=(0, 0, BAND[2], BAND[3]), keys=keys)
        hist = ctx.state.setdefault("echo", [])
        hist.append(band.copy()); del hist[:-7]
        comp = band.copy()
        for j, old in enumerate(reversed(hist[:-1])):
            a_ = 0.55 * (0.72 ** j)
            tint = old * np.array([1.0, 0.25, 0.3], np.float32)
            comp = 1 - (1 - comp) * (1 - tint * a_ * 0.6)
        paste(c, comp, 0, int(ctx.px(BAND[1])))
        px_, py_ = to_box(ctx, cx, cy, SRC_WH, BAND)
        rm = gfx.ring_mask((ctx.h, ctx.w), (ctx.px(px_), ctx.px(py_)), ctx.px(120), ctx.px(3), -90, -90 + 330 * ease_out(k * 3, 2))
        gfx.fill(c, rm, RED)
        text_on(ctx, c, "#6", 30, px_ + 132, py_ - 132, WHITE, font="mono", anchor=(0, 1))
        return c
    # 4.3 hero freeze + cut-out over red, giant 6 behind, graphics keep moving
    u = t - b(18)
    if t < b(19):
        return _hero_freeze(ctx, u)
    v = (t - b(19)) / BEAT
    img, _, _ = shot(ctx, 489.6, 491.2, 490.30 + 0.30 * v, "heat", keys={490.3: (0.70, 0.5), 490.6: (0.72, 0.5)})
    return zoom_blur(img, 0.25 * (1 - v) ** 2, 0.7, 0.5)


@functools.lru_cache(maxsize=1)
def _hero_still():
    """EDSR x4 freeze frame of #6 at 490.30 (2560 x 1072, uint8)."""
    f = clip(489.6, 491.2).frame(490.30)
    return np.ascontiguousarray(edsr(np.ascontiguousarray(f)))


def _hero_freeze(ctx, u):
    """Frozen #6 inside a tall logo-slant shard window over red; a giant black 6 behind it;
    the background shards and the window keep drifting while the image is frozen."""
    hi = _hero_still()
    c = blank(ctx, RED)
    k = u / (2 * BEAT)
    for j in range(5):  # moving shards behind
        y = (260 + j * 360 + (k * 420 + j * 90)) % (H + 400) - 200
        sh = gfx.poly_mask(ctx.w, ctx.h, [(x * ctx.s, yy * ctx.s) for x, yy in gfx.shard_pts(540 + (j % 2) * 300 - 150, y, 1400, 46)])
        gfx.fill(c, sh, BLACK, 0.16)
    # giant 6 behind, drifting left; it peeks out on the left of the window
    text_on(ctx, c, "6", 1700, 300 - 50 * k, 1010, BLACK, tracking=0)
    # the window: lands from the right along the slant, then creeps
    pa = ease_out(u / 0.12, 4)
    ux, uy = np.cos(np.radians(gfx.SLANT)), np.sin(np.radians(gfx.SLANT))
    d = (1 - pa) * 900 - 30 * k
    wcx, wcy, ww, wh = 640 + ux * d, 1000 + uy * d, 620, 1240
    pts = gfx.shard_pts(wcx, wcy, ww, wh)
    xs = [p_[0] for p_ in pts]
    bb = (int(min(xs)), int(wcy - wh / 2), int(max(xs) - min(xs)) + 2, int(wh))
    bw, bh = int(ctx.px(bb[2])), int(ctx.px(bb[3]))
    img = grade_heat(cover(hi, bw, bh, 0.70, 0.50, 1.0 + 0.05 * k, pre_sr=hi))
    m = gfx.poly_mask(bw, bh, [((x - bb[0]) * ctx.s, (y - bb[1]) * ctx.s) for x, y in pts])
    # white sticker edge, then the image
    em = gfx.poly_mask(ctx.w, ctx.h, [(x * ctx.s, y * ctx.s) for x, y in gfx.shard_pts(wcx, wcy, ww + 36, wh + 36)])
    gfx.fill(c, em, WHITE)
    paste(c, img, int(ctx.px(bb[0])), int(ctx.px(bb[1])), m)
    text_on(ctx, c, "#6", 30, wcx + ww / 2 - 40, wcy + wh / 2 + 40, WHITE, font="mono", anchor=(1, 0))
    if u < 2 / FPS:
        c = bloom(c, 0.5)
    return c


# ============================================================ 5. CLIMAX: NO LIMITS (13.431 – 20.757)
def s5_climax(t, ctx):
    if t < b(22):  # 5.1 head-on #6, compressed then easing to real time; NO / LIMITS behind the dark bike
        u = t - b(20)
        k = u / (2 * BEAT)
        g = 0.84 * (1 - (1 - min(k / 0.72, 1)) ** 1.0) if k < 0.72 else 0.84 + 0.16 * (k - 0.72) / 0.28
        src_t = 720.00 + 4.30 * g
        img, cx, cy = shot(ctx, 719.5, 724.6, src_t, "heat", keys={720.0: (0.5, 0.5), 722.0: (0.52, 0.52), 724.3: (0.47, 0.55)})
        c = img.copy()
        words = [("NO", b(20), 300)]
        tm = np.zeros((ctx.h, ctx.w), np.float32)
        for wtxt, ts, y in words:
            if t < ts:
                continue
            p = ease_out((t - ts) / 0.12, 4)
            m = gfx.text_mask(wtxt, int(560 * ctx.s), "anton", 0.0)
            sc = (1200 * ctx.s / m.shape[1]) if wtxt == "LIMITS" else (700 * ctx.s / m.shape[1])
            pm = gfx.place_mask((ctx.h, ctx.w), m, ctx.w / 2, ctx.px(y), sc * (1.25 - 0.25 * p), 0, (0.5, 0.5))
            tm = np.maximum(tm, pm)
        # luma key: dark bike/rider stays in front of the type
        l = img @ LUMA
        fg = cv2.GaussianBlur(np.clip((0.30 - l) / 0.12, 0, 1), (0, 0), 1.5)
        a = tm * (1 - fg)
        c = c * (1 - a[..., None]) + WHITE * a[..., None]
        if t >= b(21):  # LIMITS: solid, in front, on a black shard bar along the bottom
            p = ease_out((t - b(21)) / 0.12, 4)
            bar = gfx.poly_mask(ctx.w, ctx.h, [(x * ctx.s, y * ctx.s) for x, y in
                                                gfx.shard_pts(540 + (1 - p) * 1400, 1660, 1300, 300)])
            gfx.fill(c, bar, BLACK, 0.92)
            m = gfx.text_mask("LIMITS", int(560 * ctx.s), "anton", 0.0)
            sc = 960 * ctx.s / m.shape[1]
            pm = gfx.place_mask((ctx.h, ctx.w), m, ctx.w / 2 + ctx.px((1 - p) * 700), ctx.px(1660), sc * (1.15 - 0.15 * p), 0, (0.5, 0.5))
            gfx.fill(c, pm, WHITE)
        return c
    if t < b(24):  # 5.2 fly-by burst: 5 x 7 frames, motion-matched directional blur
        f = ctx.frame - round(b(22) * FPS)
        burst = [(510.10, 0, 0.5, 0.55), (650.20, 0, 0.5, 0.6), (754.20, 12, 0.6, 0.6), (856.20, -6, 0.62, 0.6),
                 (886.30, 0, 0.6, 0.6)]
        i = min(f // 7, 4)
        st, ang, cx, cy = burst[i]
        img, _, _ = shot(ctx, st - 0.4, st + 0.6, st + (f - i * 7) / FPS, "heat", cxy=(cx, cy))
        img = dir_blur(img, ang, ctx.px(34))
        if i == 3 and f - i * 7 == 0:
            img = invert(img)
        return img
    if t < b(25):  # 5.3 battle into the corner
        v = (t - b(24)) / BEAT
        img, _, _ = shot(ctx, 766.0, 767.6, 766.30 + 1.0 * v, "heat", keys={766.3: (0.47, 0.5), 767.3: (0.45, 0.55)})
        return img
    if t < b(26):  # 5.4 in-camera whip, extended blur, draining colour
        v = (t - b(25)) / BEAT
        img, _, _ = shot(ctx, 767.2, 769.0, 767.40 + 1.3 * v, "heat", cxy=(0.45, 0.5))
        img = dir_blur(img, 0, ctx.px(30 + 60 * v))
        l = (img @ LUMA)[..., None]
        return img * (1 - v * 0.7) + l * v * 0.7
    if t < b(27):  # 5.5 crash: plays, then freezes in halftone with a tracking ring
        v = t - b(26)
        src_t = 770.00 + min(v, 0.30) * (0.40 / 0.30)
        img, _, _ = shot(ctx, 769.6, 771.0, src_t, "mono", cxy=(0.52, 0.56), zoom=1.15)
        frozen = v >= 0.30
        if frozen:
            img = halftone(img, max(4, ctx.px(13)))
            pr = ease_out((v - 0.30) / 0.15, 3)
            cxp, cyp = ctx.w * 0.5, ctx.h * 0.52
            rm = gfx.ring_mask((ctx.h, ctx.w), (cxp, cyp), ctx.px(200 + 140 * (1 - pr)), ctx.px(5), -90, -90 + 360 * pr)
            gfx.fill(img, rm, RED)
            bm = gfx.brackets_mask((ctx.h, ctx.w), cxp - ctx.px(300), cyp - ctx.px(300), cxp + ctx.px(300),
                                   cyp + ctx.px(300), ctx.px(50), ctx.px(5))
            gfx.fill(img, bm, BLACK, pr)
        return img
    if t < b(28):  # 5.6 knee-down close-up at 2x, music slams back
        v = (t - b(27)) / BEAT
        img, _, _ = shot(ctx, 618.6, 620.6, 619.00 + 1.2 * v, "heat")
        if ctx.frame - round(b(27) * FPS) < 2:
            img = invert(img)
        return img
    if t < b(30):  # 5.7 podium hero hold: tall band, slow push-in
        u = t - b(28)
        k = u / (2 * BEAT)
        c = blank(ctx)
        box = (0, 420, 1080, 1080)
        img, cx, cy = shot(ctx, 902.2, 905.0, 903.00 + 1.2 * k, "heat", box=box, cxy=(0.40, 0.42), zoom=1.0 + 0.08 * k)
        paste(c, img, 0, int(ctx.px(box[1])))
        text_on(ctx, c, "#6", 30, 60, 1560, WHITE, font="mono", anchor=(0, 0))
        return c
    # 5.8 closest lean, then a film burn eats the frame
    v = (t - b(30)) / (2 * BEAT)
    img, _, _ = shot(ctx, 247.0, 248.8, 247.40 + 1.2 * v, "heat")
    burn = smoothstep(0.78, 1.0, v)
    return film_burn(img, burn, seed=3)


# ============================================================ 6. BRAND ENDING (20.757 – 25.0)
LOGO_W = 900
LOGO_CX, LOGO_CY = 540, 900


@functools.lru_cache(maxsize=2)
def _logo(s):
    L = gfx.logo_layer(int(LOGO_W * s))
    return L


def s6_ending(t, ctx):
    L = _logo(ctx.s)
    lh, lw = L["W"].shape
    ox, oy = int(ctx.w / 2 - lw / 2), int(ctx.px(LOGO_CY) - lh / 2)
    c = blank(ctx)
    lock = {"A": b(32), "B": b(32) + BEAT / 2, "C": b(33), "D": b(33) + BEAT / 2}
    fills = {"A": (489.0, 491.0, 489.20), "B": (45.4, 47.6, 46.00), "C": (721.0, 723.0, 721.50), "D": (903.0, 905.0, 903.50)}
    white_at = {"A": b(34), "B": b(34) + BEAT / 4, "C": b(34) + BEAT / 2, "D": b(34) + 3 * BEAT / 4}
    ux, uy = np.cos(np.radians(gfx.SLANT)), np.sin(np.radians(gfx.SLANT))
    glitch0 = b(35)
    slam = b(36)
    if t >= slam:  # 6.4 full logo slam + tapes
        u = t - slam
        p = ease_out(u / 0.14, 4)
        sc = 1.06 - 0.06 * p
        shards = np.maximum.reduce([L[k] for k in "ABCD"])
        lay = np.zeros((lh, lw, 3), np.float32) + shards[..., None]
        lay = lay * (1 - L["W"][..., None]) + RED * L["W"][..., None]
        al = np.maximum(shards, L["W"])
        lay = cv2.resize(lay, None, fx=sc, fy=sc); al = cv2.resize(al, (lay.shape[1], lay.shape[0]))
        paste(c, lay, int(ctx.w / 2 - lay.shape[1] / 2), int(ctx.px(LOGO_CY) - lay.shape[0] / 2), al)
        # tapes: a red bar under the wordmark from the left, a thin white bar from the right; then drift
        pt = ease_out(u / 0.23, 4)
        drift = u * 14
        red_bar = gfx.shard_pts(-700 + 1140 * pt + drift, LOGO_CY + 330, 1000, 20)
        wht_bar = gfx.shard_pts(1700 - 1080 * pt - drift, LOGO_CY - 330, 420, 6)
        gfx.fill(c, gfx.poly_mask(ctx.w, ctx.h, [(x * ctx.s, y * ctx.s) for x, y in red_bar]), RED)
        gfx.fill(c, gfx.poly_mask(ctx.w, ctx.h, [(x * ctx.s, y * ctx.s) for x, y in wht_bar]), WHITE)
        if u < 1 / FPS:
            c = bloom(c, 0.45)
        return c
    if t >= glitch0:  # 6.3 negative, then a partial wordmark in outline, then shards alone
        f = ctx.frame - round(glitch0 * FPS)
        shards = np.maximum.reduce([L[k] for k in "ABCD"])
        if f < 2:  # negative of the full logo
            c[:] = 1.0
            al = np.maximum(shards, L["W"])
            paste(c, np.zeros((lh, lw, 3), np.float32) + np.array([0, 0.98, 0.76], np.float32) * L["W"][..., None], ox, oy, al)
            return c
        if f < 4:  # "GP" only, outline, wrong colour
            Wm = L["W"].copy(); Wm[:, :int(lw * 0.66)] = 0; Wm[:, int(lw * 0.965):] = 0
            er = cv2.erode(Wm, np.ones((max(2, int(6 * ctx.s)),) * 2, np.uint8))
            outline = np.clip(Wm - er, 0, 1)
            paste(c, np.zeros((lh, lw, 3), np.float32) + np.array([0, 0.95, 0.8], np.float32), ox, oy, outline)
            return c
        paste(c, np.ones((lh, lw, 3), np.float32), ox, oy, shards)
        return c
    # 6.1 / 6.2 shards fly in carrying footage, then drain to white
    for kname in "ABCD":
        if t < lock[kname] - 0.2:
            continue
        p = ease_out((t - (lock[kname] - 0.2)) / 0.2, 4)
        d = (1 - p) * 1500
        m = L[kname]
        ys, xs = np.where(m > 0.05)
        bx0, bx1, by0, by1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        sub = m[by0:by1, bx0:bx1]
        a, z, st = fills[kname]
        if t < white_at[kname]:
            img, _, _ = shot(ctx, a, z, st + (t - lock[kname] + 0.2), "heat", box=(0, 0, sub.shape[1] / ctx.s, sub.shape[0] / ctx.s), zoom=1.3)
            img = cv2.resize(img, (sub.shape[1], sub.shape[0]))
            ff = (t - white_at[kname]) * FPS
        else:
            ff = (t - white_at[kname]) * FPS
            img = np.ones((sub.shape[0], sub.shape[1], 3), np.float32)
            if ff < 2:
                img = img * 0 + np.array([0.0, 0.0, 0.0], np.float32)  # two black frames: a hard flicker
        px_ = ox + bx0 - int(ctx.px(ux * d)); py_ = oy + by0 - int(ctx.px(uy * d))
        paste(c, img, px_, py_, sub)
        if 0 <= (t - lock[kname]) * FPS < 1:
            edge = np.clip(sub - cv2.erode(sub, np.ones((3, 3), np.uint8)), 0, 1)
            paste(c, np.ones_like(img), px_, py_, edge)
    if t < b(32) + 2 / FPS:  # carry the film burn across the cut
        c = film_burn(c, 1 - (t - b(32)) * 15, seed=3)
    return c


# ============================================================ assembly
def corner(ctx, c, t):
    if not (b(0) <= t < b(32)):
        return c
    if b(18) <= t < b(19):  # hide on the red hero panel (keeps the panel graphic)
        return c
    rgb, al = _corner(ctx.s)
    paste(c, rgb, int(ctx.px(48)), int(ctx.px(64)), al, 0.92)
    return c


@functools.lru_cache(maxsize=2)
def _corner(s):
    return gfx.corner_logo(int(150 * s))


def frame(t, ctx):
    if t < b(0):
        c = s1_tension(t, ctx)
    elif t < b(4):
        c = s2_hook(t, ctx)
    elif t < b(12):
        c = s3_build(t, ctx)
    elif t < b(20):
        c = s4_experimental(t, ctx)
    elif t < b(32):
        c = s5_climax(t, ctx)
    else:
        c = s6_ending(t, ctx)
    return corner(ctx, c, t)
