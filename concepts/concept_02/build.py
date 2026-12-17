"""CONCEPT 02 — AFTERIMAGE.  Time as material.  At speed a moment is not a point but a smear: every bike is
shown in several moments at once — chronophotography from a clean plate, slit-scan and radial time
displacement, long exposure, and a logo that arrives as a retinal afterimage after the frame burns out.
Usage: python3 build.py [e1 e2 e3] [--stills]"""
import os, sys, functools
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_lib"))
import cx
from cx import P, Vec, ease_out, ease_in, smoothstep

HERE = os.path.dirname(os.path.abspath(__file__))
GR = os.path.join(HERE, "graphics")
NIGHT = cx.hexc("#0A0908")
AMBER = cx.hexc("#FF9A3C")
WARM = cx.hexc("#FFE9CF")
TEAL = cx.hexc("#0E2A2E")


def ease_io(u):
    u = float(np.clip(u, 0, 1)); return u * u * (3 - 2 * u)


def tungsten(img, desat=0.35, con=1.28):
    """Night long-exposure grade: crushed blacks, amber highlights, teal shadows."""
    l = (img @ cx.LUMA)[..., None]
    x = img * (1 - desat) + l * desat
    x = np.clip((x - 0.42) * con + 0.42, 0, 1)
    l2 = (x @ cx.LUMA)[..., None]
    x = x * (1 - 0.35) + (TEAL * (1 - l2) + AMBER * l2) * 0.35 * (0.6 + 0.4 * l2)
    return np.clip(x, 0, 1)


def caps(v, s, x, y, size=24, col=WARM, alpha=0.85, anchor=(0, 0), track=0.28):
    v.text(s, P(x), P(y), cx.font(cx.INTER, size, 500), Vec.paint(col, alpha), anchor=anchor, tracking=track)


def serif_echo(canvas, text, x, y, size, t, t_in, italic=True, col=WARM, n_echo=6, travel=260, lag=0.035, anchor=(0, 1)):
    """Serif word sliding in from the right, leaving its own afterimages (amber echoes, older = fainter)."""
    if t < t_in:
        return
    f = cx.font(cx.SERIF_I if italic else cx.SERIF, size)
    v = Vec()
    for j in range(n_echo, -1, -1):
        tt = t - j * lag
        k = ease_out((tt - t_in) / 0.45, 4)
        if tt < t_in:
            continue
        a = 1.0 if j == 0 else 0.42 * (0.72 ** j)
        cc = col if j == 0 else AMBER
        v.text(text, P(x + (1 - k) * travel), P(y), f, Vec.paint(cc, a), anchor=anchor, tracking=-0.01)
    v.over(canvas)


# ================================================================== E1  CHRONOGRAPH (clean-plate multiple exposure)
A1, Z1 = 666.0, 668.4
E1_DUR, E1_S0 = 5.4, cx.SONG_DROP - 2.442   # the drop lands at local 2.442


@functools.lru_cache(maxsize=1)
def plate_666():
    p = os.path.join(GR, "plate_666.png")
    if os.path.exists(p):
        return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    fr = np.stack([cx.src(A1, Z1, t) for t in np.arange(A1, Z1, 1 / 24)])
    med = np.median(fr, axis=0).astype(np.float32)
    cv2.imwrite(p, cv2.cvtColor((med * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
    return med


@functools.lru_cache(maxsize=256)
def stamp(t_q):
    """Bike(s) at source time t_q: (rgb, alpha) in source px, from the difference to the clean plate."""
    f = cx.src(A1, Z1, t_q, smooth=True)
    d = np.abs(f - plate_666()).max(axis=2)
    d = cv2.GaussianBlur(d, (0, 0), 1.2)
    m = smoothstep(0.10, 0.22, d).astype(np.float32)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    m[:40] = 0  # spectators / flags at the top edge are not part of the exposure
    return f, cv2.GaussianBlur(m, (0, 0), 0.8)


BAND1 = (0, 430, 1080, 720)   # x, y, w, h (design px)
CROP1 = (120, 545)            # source x range shown


def src_to_band():
    sx = BAND1[2] / (CROP1[1] - CROP1[0])
    return np.array([[sx * cx.S, 0, (-CROP1[0] * sx) * cx.S], [0, sx * cx.S, (BAND1[1] + (BAND1[3] - 268 * sx) / 2) * cx.S]])


def e1(t, ctx):
    c = cx.blank(NIGHT)
    M = src_to_band()
    # source time: slow (0.45x) before the drop, real time after it
    drop = 2.442
    st = A1 + 0.45 * min(t, drop) + max(0.0, t - drop) * 0.75
    st = min(st, Z1 - 0.02)
    plate = tungsten(plate_666(), desat=0.75, con=1.1) * 0.42
    acc = plate.copy()
    # stroboscope: one stamp every 1/6 s of source time (tightening to 1/12 s after the drop)
    step = 0.40 if t < drop else 0.20
    ts = np.arange(A1, st, step)
    n = len(ts)
    for i, ti in enumerate(ts):
        f, m = stamp(round(ti * 96) / 96)
        age = (n - i) / max(n, 1)
        g = tungsten(f, desat=0.2)
        col = g * (1 - 0.6 * age) + (f @ cx.LUMA)[..., None] * AMBER * 1.3 * 0.6 * age
        a = m * (0.9 - 0.45 * age)
        acc = acc * (1 - a[..., None]) + col * a[..., None]
    f, m = stamp(round(st * 96) / 96)
    acc = acc * (1 - m[..., None]) + tungsten(f, desat=0.1) * m[..., None]
    rgb, al = cx.place((np.clip(acc, 0, 1) * 255).astype(np.uint8), M)
    y0, y1 = int(P(BAND1[1])), int(P(BAND1[1] + BAND1[3]))
    band_mask = np.zeros_like(al); band_mask[y0:y1] = 1
    al = al * band_mask
    c = c * (1 - al[..., None]) + cx.bloom(rgb, 0.18) * al[..., None]
    v = Vec()
    caps(v, f"{A1:.1f} — {st:.2f} S", 72, 1190, 22)
    caps(v, f"{n + 1:02d} EXPOSURES · ONE FRAME", 1008, 1190, 22, anchor=(1, 0))
    caps(v, "AFTERIMAGE", 72, 80, 22, alpha=0.6); caps(v, "01 / CHRONOGRAPH", 1008, 80, 22, alpha=0.6, anchor=(1, 0))
    v.over(c)
    serif_echo(c, "all at", 72, 1530, 250, t, drop + cx.BEAT * 1)
    serif_echo(c, "once.", 330, 1760, 250, t, drop + cx.BEAT * 2)
    return c


def e1_sound(path):
    s = cx.Sound(E1_DUR, E1_S0)
    s.eng(0.0, A1, 2.442, -10, speed=0.45 * 2.442 / 2.442)      # engine at 0.45x speed: pitched down, stretched
    s.eng(2.442, A1 + 1.1, 2.9, -12)
    for k in range(0, 14):
        tt = k / 6 / 0.45 if k / 6 / 0.45 < 2.442 else None
        if tt is not None:
            s.fx(tt, cx.A.ping(0.5, f=880, seed=100 + k, pan=-0.3 + 0.05 * k), -24)
    s.fx(2.442, cx.A.sub_impact(1.4), -6)
    env = lambda tt: np.clip(0.35 + 0.65 * (tt >= 2.442), 0, 1)
    def prep(m):
        m.lowpass_window("music", 0.0, 2.44, f=600, xf=0.05)
    return s.write(path, music_env=env, prep=prep)


# ================================================================== E2  TIME DISPLACEMENT
E2_DUR, E2_S0 = 5.0, cx.B(8) - 0.3
def tb(k):
    return 0.3 + cx.BEAT * k


@functools.lru_cache(maxsize=400)
def covered(a, z, tq, cx_, cy_, zoom):
    return cx.foot(a, z, tq, cx.OW, cx.OH, cx_, cy_, zoom, smooth=True)


def time_mapped(a, z, base_t, gmap, span, cxy=(0.5, 0.5), zoom=1.0, nq=14):
    """Each pixel shows source time base_t - span * gmap(px) (gmap in 0..1), blending the two nearest of
    nq quantised times so the displacement is smooth."""
    lv = np.linspace(0, 1, nq)
    out = np.zeros((cx.OH, cx.OW, 3), np.float32)
    idx = np.clip(gmap * (nq - 1), 0, nq - 1 - 1e-6)
    i0 = np.floor(idx).astype(np.int32); w1 = (idx - i0)[..., None]
    for i in range(nq):
        sel0 = (i0 == i); sel1 = (i0 == i - 1)
        if not (sel0.any() or sel1.any()):
            continue
        tq = round(max(a, min(z, base_t - span * lv[i])) * 96) / 96
        F = covered(a, z, tq, cxy[0], cxy[1], zoom)
        wgt = np.where(sel0[..., None], 1 - w1, 0) + np.where(sel1[..., None], w1, 0)
        out += F * wgt
    return out


YY, XX = np.mgrid[0:cx.OH, 0:cx.OW].astype(np.float32)
RAD = np.sqrt(((XX - cx.OW / 2) / cx.OW) ** 2 + ((YY - cx.OH * 0.47) / cx.OH) ** 2 * 1.2)
RAD = (RAD / RAD.max()).astype(np.float32)
NSTRIP = 8
STRIP_I = np.floor(XX / cx.OW * NSTRIP).clip(0, NSTRIP - 1)
STRIPS = (np.abs(STRIP_I - (NSTRIP - 1) / 2) / ((NSTRIP - 1) / 2)).astype(np.float32)   # centre now, edges earlier
GAPS = ((XX % (cx.OW / NSTRIP)) < P(7)).astype(np.float32) * (STRIP_I > 0)
ROWS = (YY / cx.OH).astype(np.float32)


def e2(t, ctx):
    tr_a, tr_b = tb(4), tb(5)            # the time-front crosses the frame on beat 4 -> 5
    # A: #6 head-on, radial displacement: the frame's edges lag behind its centre; it surges on each beat
    k_beat = (t - 0.3) % cx.BEAT / cx.BEAT
    surge = 0.35 + 0.65 * (1 - ease_out(k_beat, 2))
    A = None
    if t < tr_b:
        A = time_mapped(719.6, 723.6, 720.7 + 0.55 * t, STRIPS, surge, (0.5, 0.52), 1.0, nq=5)
        A = A * (1 - GAPS[..., None])
    B_ = None
    if t >= tr_a:
        # B: side fly-by, slit-scan by rows: the bike shears forward through time
        span = 0.10 + 0.22 * smoothstep(tr_b, tr_b + 1.2, t)
        B_ = time_mapped(649.6, 651.0, 650.00 + 0.5 * (t - tr_a), ROWS, span, (0.5, 0.6), 1.0)
    if A is not None and B_ is not None:
        # diagonal time-front: behind it, the new shot; a luminous seam where the two times meet
        u = ease_io((t - tr_a) / (tr_b - tr_a))
        g = (XX / cx.OW * 0.55 + YY / cx.OH * 0.45)
        front = -0.08 + 1.16 * u
        m = smoothstep(front - 0.015, front + 0.015, g)[..., None]   # 1 ahead of front = A
        img = B_ * (1 - m) + A * m
        seam = np.exp(-((g - front) / 0.012) ** 2)[..., None]
        img = img + seam * AMBER * 0.9
    else:
        img = A if A is not None else B_
    img = tungsten(img, desat=0.25, con=1.22)
    img = cx.bloom(img, 0.22)
    v = Vec()
    caps(v, "AFTERIMAGE", 72, 80, 22, alpha=0.6); caps(v, "02 / DISPLACEMENT", 1008, 80, 22, alpha=0.6, anchor=(1, 0))
    caps(v, ("OUTER STRIPS " + f"{surge:.2f}" + " S BEHIND THE CENTRE") if t < tr_a else "EACH ROW A LITTLE LATER", 72, 1800, 22)
    v.over(img)
    serif_echo(img, "time", 72, 560, 330, t, tb(1), travel=420)
    serif_echo(img, "bends", 200, 1560, 330, t, tb(6), travel=420)
    return img


def e2_sound(path):
    s = cx.Sound(E2_DUR, E2_S0)
    s.eng(0.0, 720.0, tb(5), -10, speed=0.55)
    s.eng(tb(4), 650.0, 1.4, -6, speed=0.5)
    for k in range(0, 5):
        s.fx(tb(k), cx.A.reverse_impact(0.45, seed=200 + k), -18)
    s.fx(tb(4), cx.A.whoosh(0.6, seed=210, pan_from=-0.8, pan_to=0.8), -9)
    return s.write(path)


# ================================================================== E3  AFTERIMAGE (long exposure -> burn -> retinal logo)
E3_DUR, E3_S0 = 4.8, 33.724 - 2.6
BURN = 2.6
LOGO_W = 860


@functools.lru_cache(maxsize=2)
def logo_masks():
    L = cx.G.logo_layer(int(P(LOGO_W)))
    return {k: L[k].astype(np.float32) for k in "ABCDW"}


def e3(t, ctx):
    if t < BURN:
        # long exposure: lighten-blend of a sliding window that widens from 0.15 s to 1.2 s; exposure climbs
        a, z = 753.6, 755.4
        st = 753.70 + t * 0.55
        win = 0.12 + 0.55 * (t / BURN) ** 1.5
        mx, sm, n = None, None, 0
        for ti in np.arange(st - win, st + 1e-6, 1 / 48):
            F = covered(a, z, round(max(a, ti) * 96) / 96, 0.5, 0.58, 1.0)
            mx = F if mx is None else np.maximum(mx, F)
            sm = F.copy() if sm is None else sm + F
            n += 1
        acc = 0.62 * sm / n + 0.38 * mx * 0.92   # shutter blur + highlight trails
        gain = 1.0 + 3.0 * (t / BURN) ** 9
        img = tungsten(np.clip(acc * gain, 0, 1), desat=0.2, con=1.15)
        img = cx.bloom(img, 0.2 + 0.7 * (t / BURN) ** 9)
        w = smoothstep(BURN - 0.25, BURN, t)
        img = img * (1 - w) + WARM * w
        v = Vec()
        caps(v, "AFTERIMAGE", 72, 80, 22, alpha=0.6); caps(v, "03 / EXPOSURE", 1008, 80, 22, alpha=0.6, anchor=(1, 0))
        caps(v, f"SHUTTER OPEN {win:.2f} S", 72, 1800, 22)
        v.over(img)
        return img
    u = t - BURN
    # the burn: white, collapsing to black in 0.35 s ...
    c = cx.blank(NIGHT)
    white = 1 - ease_out(u / 0.35, 2)
    L = logo_masks()
    lh, lw = L["W"].shape
    ox, oy = (cx.OW - lw) // 2, int(P(960) - lh / 2)
    # ... leaving the logo as an afterimage: complementary colours, soft, drifting like an eye movement,
    # that develops into the true logo (white shards, red wordmark) and settles
    dev = ease_io((u - 0.55) / 0.9)
    blur = P(26) * (1 - dev) + 0.01
    drift = np.array([np.sin(u * 2.1) * P(14), np.cos(u * 1.7) * P(10)]) * (1 - dev)
    shards = np.maximum.reduce([L[k] for k in "ABCD"])
    col_sh = np.array([0.55, 0.62, 0.95], np.float32) * (1 - dev) + np.array([1, 1, 1], np.float32) * dev    # afterimage of white: cool
    col_w = np.array([0.15, 0.95, 0.85], np.float32) * (1 - dev) + cx.RED * dev                            # afterimage of red: cyan
    vis = smoothstep(0.08, 0.45, u) * (0.55 + 0.45 * dev) * (1 + 0.12 * np.sin(u * 9) * (1 - dev))
    for m, col in ((shards, col_sh), (L["W"], col_w)):
        mm = cv2.GaussianBlur(m, (0, 0), blur) if blur > 0.5 else m
        if dev < 1:   # a faint second image, like a retinal ghost, offset and fading
            g2 = cv2.GaussianBlur(m, (0, 0), blur * 2 + 1) * 0.35 * (1 - dev)
            cx.paste(c, np.ones((lh, lw, 3), np.float32) * col, ox + drift[0] * 3 + P(18), oy + drift[1] * 3, g2, vis)
        cx.paste(c, np.ones((lh, lw, 3), np.float32) * col, ox + drift[0], oy + drift[1], mm, vis)
    c = c * (1 - white) + WARM * white
    return c


def e3_sound(path):
    s = cx.Sound(E3_DUR, E3_S0)
    s.eng(0.0, 753.70, BURN, -9, speed=0.55)
    s.fx(0.4, cx.A.riser(BURN - 0.4, seed=300), -12)
    s.fx(BURN, cx.A.sub_impact(1.8, seed=301), -2)
    # tinnitus: the sound's own afterimage after the music stops, fading as the logo develops
    n = int((E3_DUR - BURN) * cx.A.SR); tt = np.arange(n) / cx.A.SR
    ring = np.sin(2 * np.pi * 3520 * tt) * np.exp(-tt * 1.6) * 0.18 + np.sin(2 * np.pi * 3527 * tt) * np.exp(-tt * 1.6) * 0.1
    s.fx(BURN + 0.05, cx.A.stereo(ring.astype(np.float32)), -6)
    def prep(m):
        m.cut_after("music", BURN)
    return s.write(path, prep=prep)


EXPS = {"e1": (e1, E1_DUR, e1_sound, "C02_E1_chronograph"),
        "e2": (e2, E2_DUR, e2_sound, "C02_E2_time_displacement"),
        "e3": (e3, E3_DUR, e3_sound, "C02_E3_afterimage_logo")}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for name in args or list(EXPS):
        fn, dur, snd, out = EXPS[name]
        if "--stills" in sys.argv:
            print(cx.stills(fn, np.linspace(0.2, dur - 0.05, 12), os.path.join(GR, f"{out}_stills.jpg"), cols=6))
            continue
        wav = os.path.join(GR, f"{out}.wav")
        print(name, "audio", snd(wav))
        cx.render(fn, dur, os.path.join(HERE, f"{out}.mp4"), wav, grain_amt=0.04)
