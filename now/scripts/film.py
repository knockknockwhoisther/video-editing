"""NOW IS A SURFACE: the film. Every image is the intersection of a surface with blocks of time.
Song: 'Zindagi Meri Dance Dance' 1:30.58 -> 2:26.1. 23.976 fps, 1920x1080."""
import numpy as np, cv2, math, json, functools, sys
import now as N, view3d as V3
sx = N.sx
W, H, FPS = N.W, N.H, N.FPS; XX, YY = N.XX, N.YY; CX, CY = W / 2, H / 2
NF = 1380
M = json.load(open('/home/user/video-editing/now/analysis/music.json')); BASS = np.array(M['bass']); VOC = np.array(M['voc']); KICKS = M['kicks']
SUB = np.load('/home/user/video-editing/now/analysis/subjects.npz'); RIDER, CAR = SUB['rider'], SUB['car']
HAIR = np.array([1.0, 0.97, 0.9], np.float32)
def bass(n): return float(BASS[min(n, len(BASS) - 1)])
def pulse(n, decay=5.0, a=None, b=None):
    return sum(math.exp(-(n - k) / decay) for k in KICKS if k <= n and n - k < 40 and (a is None or a <= k < b))
def kicks_in(a, b): return [k for k in KICKS if a <= k < b]
def ease(x): return sx.ease(x)
def ease5(x): return sx.ease5(x)
def lerp(a, b, x): return a + (b - a) * x
# ---------------------------------------------------------------- look
def grade(img, sat=0.9):
    l = img @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    img = l[..., None] + (img - l[..., None]) * sat
    img = np.clip((img - 0.5) * 1.06 + 0.5, 0, 1)
    return img + np.array([-0.005, 0.0, 0.012], np.float32) * (1 - l[..., None])
@functools.lru_cache(maxsize=1)
def vignette():
    r = np.sqrt(((XX - CX) / CX) ** 2 + ((YY - CY) / CY) ** 2) / 1.414; return (1 - 0.16 * r ** 2.2)[..., None]
def finish(img, n, g=0.016):
    return np.clip(sx.grain(img * vignette(), n, g, 2), 0, 1)
def hairline(img, edge, a=0.85):
    e = cv2.GaussianBlur(np.clip(edge, 0, 1).astype(np.float32), (0, 0), 0.7); e = np.clip(e * 2.2, 0, 1)[..., None]
    return img * (1 - e * a) + HAIR * e * a
def step_edge(d, w=1.1): return np.clip(1 - np.abs(d) / w, 0, 1)
# ================================================================ S1 RULE (0-217): causeway
def s1(n):
    tb = 10 + n * 0.55
    if n < 109:   # a fold: one side of a rotating line is 1.5 s ahead; the step jumps on kicks
        th = math.radians(n * 0.55); nx, ny = -math.sin(th), math.cos(th)
        d = (XX - CX) * nx + (YY - CY) * ny
        D = 30 + 22 * pulse(n, 4.0) + 10 * bass(n)
        s = tb + D / (1 + np.exp(np.clip(-d / 1.2, -50, 50)))
        img, _ = N.sample('causeway', s); img = grade(img)
        return finish(hairline(img, step_edge(d)), n)
    # the whole surface tilts and turns once around; then hands over to the rider block across a diagonal seam
    u = (n - 109) / 108; A = 0.042 * math.sin(math.pi * min(1, u * 1.15)); ph = 2 * math.pi * u
    g = tb + (n - 195) * 1.55 * (n >= 195) + A * ((XX - CX) * math.cos(ph) + (YY - CY) * math.sin(ph))
    if n >= 192: g = g + 0.03 * ease((n - 192) / 10) * ((XX - CX) + (YY - CY) * 0.6)
    reel = N.Reel([('causeway', 0, 130), ('rider', 0, 61)])
    img, cov, edge = reel.image(g); img = grade(img)
    return finish(hairline(img, edge), n)
# ================================================================ S2 ECHO (217-434): rider rings -> dust ribbon
def terraces(n, cx, cy, bw=30.0, dt=3.0, cap=14, a0=217):
    """fine concentric time terraces around the subject, flowing outward with the music: each band a few frames
    older than the one inside it, so the subject's recent positions fall into the bands as fragments."""
    ph = (n - a0) * 2.6 + 34 * sum(pulse(m, 6.0) for m in (n,)) ; r = np.hypot(XX - cx, YY - cy)
    k = np.clip(np.floor((r - ph % bw) / bw) + 1, 0, cap)
    return -k * dt * (1 + 0.55 * bass(n)), r
def s2(n):
    if n < 326:
        tb = 12 + (n - 217) * 0.42; ri = int(min(60, max(0, tb))); cx, cy = RIDER[ri]
        off, r = terraces(n, cx, cy, cap=int(4 + 10 * ease((n - 217) / 40)))
        img, _ = N.sample('rider', tb + off); img = grade(img)
        return finish(img, n)
    # dust: the next block erupts from a ring centred on the rider, then the car is stretched along its path
    tbd = 4 + (n - 326) * 0.44
    if n < 352:
        tbr = 12 + (n - 217) * 0.42; cx, cy = RIDER[int(min(60, tbr))]
        off, r = terraces(n, cx, cy); edge = np.zeros((H, W), np.float32)
        ra, _ = N.sample('rider', tbr + off); rb, _ = N.sample('dust', np.full((H, W), tbd, np.float32))
        R = ((n - 326) / 26) ** 1.6 * 2300; r = np.hypot(XX - cx, YY - cy); m = (r < R).astype(np.float32)[..., None]
        img = grade(ra * (1 - m) + rb * m); return finish(hairline(img, np.maximum(edge * (1 - m[..., 0]), step_edge(r - R, 1.4))), n)
    ax = 0.030 * (0.6 + 0.6 * bass(n)) * ease((n - 352) / 20) * (1 - ease((n - 418) / 12))
    g = tbd + ax * (XX - CX) - 0.012 * ease((n - 352) / 20) * (YY - CY)
    if n >= 420:   # hand-over to the chase block: the surface sweeps through the end of dust
        g = g + (n - 420) * 3.2 + 0.05 * (XX - CX + YY - CY) * ease((n - 420) / 6)
    reel = N.Reel([('dust', 0, 57), ('chase', 0, 93)]); img, cov, edge = reel.image(g); img = grade(img)
    return finish(hairline(img, edge), n)
# ================================================================ S3 OBJECT (434-678): the chase as a block
def tb_chase(n): return min(88.0, 6 + (n - 434) * 0.34)
def cam_s3(n):
    zf = tb_chase(n) * 24.0     # the front face sits at depth tb*TS3: the flat camera must stand 2200 in front of it
    E0 = np.array([CX, CY, zf - 2200.0]); T0 = np.array([CX, CY, zf])
    E1 = np.array([-650.0, -700.0, -800.0]); T1 = np.array([960.0, 560.0, 1250.0])
    zc = (tb_chase(n) * 24.0 + 91 * 24.0) / 2; Tc = np.array([960.0, 540.0, zc])   # orbit the block's true centre
    E2 = Tc + np.array([2300.0, -1000.0, -900.0]); T2 = Tc
    E3 = Tc + np.array([1700.0, -1500.0, -1100.0])
    if n < 470: return E0, T0, 2200.0
    if n < 560: a = ease5((n - 470) / 90); return lerp(E0, E1, a), lerp(T0, T1, a), lerp(2200.0, 1450.0, a)
    if n < 618: a = ease5((n - 560) / 58); return lerp(E1, E2, a), T1 * (1 - a) + T2 * a, lerp(1450.0, 1650.0, a)
    if n < 656: a = ease((n - 618) / 38); return lerp(E2, E3, a), T2, 1650.0
    a = ease5((n - 656) / 22); return lerp(E3, E0, a), lerp(T2, T0, a), lerp(1650.0, 2200.0, a)
@functools.lru_cache(maxsize=1)
def car_points():
    ts, ys, xs = np.nonzero(CAR); v = N.V('chase'); col = v[ts, ys * 2, xs * 2].astype(np.float32) / 255
    return ts.astype(np.float32), np.stack([xs * 2.0, ys * 2.0], 1), col
def s3(n):
    tb = tb_chase(n); eye, tgt, f = cam_s3(n)
    front, _ = N.sample('chase', np.full((H, W), tb, np.float32)); front = grade(front)
    if n < 470: return finish(front, n)
    R, t = V3.look_at(eye, tgt); Kf = V3.K(f); TS3 = 24.0
    ts, xy, col = car_points(); keep = ts >= tb
    P = np.c_[xy[keep], ts[keep] * TS3]; c = col[keep] * 0.05 * np.array([0.75, 0.95, 1.25]) + np.array([0.004, 0.008, 0.014])   # a cold trace, not a flame
    tube = V3.splat_add(np.zeros((H, W, 3), np.float32), P, c, R, t, Kf, 1.0)
    bg = np.zeros((H, W, 3), np.float32) + (0.008 + 0.03 * (YY / H) ** 2)[..., None]
    img = V3.block(bg, 'chase', R, t, Kf, z_from=tb, front=(front * 255).astype(np.uint8), side_alpha=0.9, edges=0.35, tsc=TS3, interior=lambda cv: cv + tube)
    fq = np.array([[0, 0, tb * TS3], [W, 0, tb * TS3], [W, H, tb * TS3], [0, H, tb * TS3]], np.float64)
    fm = V3.warp_face(np.zeros((H, W, 3), np.float32), np.ones((8, 8, 3), np.float32), fq, R, t, Kf)[..., :1]
    img = img + tube * (1.4 * (1 - fm) + 0.8 * fm)   # the route: the car's whole past, lit inside the block          # the route glows through the glass, never through the cut face
    return finish(img, n, 0.012)
# ================================================================ S4 MEDIA (678-896)
RNG = np.random.default_rng(11); PH = RNG.uniform(0, 6.28, 6)
def ycc_delay(img, px=4):
    ycc = cv2.cvtColor(img.astype(np.float32), cv2.COLOR_RGB2YCrCb); ycc[..., 1:] = np.roll(cv2.blur(ycc[..., 1:], (7, 1)), px, axis=1)
    return np.clip(cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB), 0, 1)
def s4_tape(n):
    """magnetic tape: time-base error is a per-scanline time offset plus horizontal jitter; tears jump a band of
    lines forward in time; head-switching bends the bottom lines. The tear that swallows the frame is the next shot."""
    tb = (n - 678) * 0.8; y = YY[:, :1]
    j = 1.3 * np.sin(y / 83 + n * 0.21 + PH[0]) + 0.7 * np.sin(y / 31 - n * 0.37 + PH[1])
    dx = 4.0 * np.sin(y / 47 + n * 0.9 + PH[2]) + 2.0 * np.sin(y / 13 + n * 1.7)
    dx = dx + np.where(y > 1032, (y - 1032) * 0.9, 0)
    tear = np.zeros_like(y); te = np.zeros_like(y)
    for k in kicks_in(678, n + 1):
        rr = np.random.default_rng(k); y0 = rr.uniform(80, 900); hh = rr.uniform(30, 110) * (1 + 0.4 * bass(k))
        a = math.exp(-(n - k) / 5); band = ((y > y0) & (y < y0 + hh)).astype(np.float32)
        tear += band * 11 * a; dx = dx + band * 45 * a; te = np.maximum(te, (np.abs(y - y0) < 1.5) * a + (np.abs(y - y0 - hh) < 1.5) * a)
    s = tb + j + tear; s = np.broadcast_to(s, (H, W)).astype(np.float32)
    if n >= 718:   # the tear opens to the next block
        R = ease((n - 718) / 14) * 600; band = (np.abs(YY - 540) < R)
        s = np.where(band, 1000 + (n - 718) * 0.62, s)
    dxx = np.broadcast_to(dx, (H, W)).astype(np.float32)
    reel = N.Reel([('chicane', 0, 47)]); a_img, _ = N.sample('chicane', np.minimum(s, 46.9), dx=dxx)
    if n >= 718:
        o_img, _ = N.sample('orbit', np.full((H, W), 2 + (n - 718) * 0.62, np.float32)); m = (s >= 1000).astype(np.float32)[..., None]
        a_img = a_img * (1 - m) + o_img * m; te = np.maximum(np.broadcast_to(te, (H, W)), step_edge(np.abs(YY - 540) - ease((n - 718) / 14) * 600, 1.3))
    img = ycc_delay(grade(a_img, 0.85)); img = img + (np.random.default_rng(n).random((H, 1)) < 0.004)[..., None] * 0.35
    return finish(hairline(img, np.broadcast_to(te, (H, W)), 0.6), n, 0.02)
def s4_crt(n):
    """electron beam: each scanline is drawn later than the one above (the surface leans in time down the frame);
    the region below the beam still glows from the previous pass; phosphor persistence = thickness of the surface."""
    tb = 2 + (n - 732) * 0.62; per = 13.6; ph = ((n - 732) % per) / per; yb = ph * H
    R = 9.0; s_now = tb + (YY / H) * R; s_old = s_now - per * 0.62
    below = (YY > yb).astype(np.float32)
    s = s_now * (1 - below) + s_old * below
    nxt = n >= 773
    a, _ = N.sample('orbit', np.minimum(s, 39)); b, _ = N.sample('orbit', np.minimum(np.maximum(s - 1.2, 0), 39))
    img = a * 0.68 + b * 0.32
    dec = np.exp(-np.clip(YY - yb, 0, None) / 700)[..., None] * below[..., None] + (1 - below[..., None]); img = img * (0.35 + 0.65 * dec)
    if nxt:   # the beam draws the next block
        u = (n - 773) / 14; yb2 = u * H; d, _ = N.sample('donut', np.full((H, W), 0.0, np.float32)); m = (YY < yb2).astype(np.float32)[..., None]
        img = img * (1 - m) + d * m; yb = yb2
    img = grade(img, 0.88); beam = np.exp(-((YY - yb) / 2.2) ** 2)[..., None]; img = img + beam * np.array([0.9, 0.95, 1.0]) * 0.8
    return finish(img, n, 0.018)
def s4_film(n):
    """film: an 18 fps intermittent surface (held, then jumping), gate weave, the previous frame persisting in the
    shutter, a frame slip that rolls the frame line through the picture; the last roll brings in the next shot."""
    k = math.floor((n - 787) * 0.75); tb = k / 0.75 * 0.6
    rr = np.random.default_rng(k + 7); dx, dy = rr.uniform(-3, 3), rr.uniform(-2.5, 2.5)
    roll = 0.0; nxt = False
    for kk in kicks_in(800, 830)[:1]:
        if kk <= n < kk + 8: roll = ease((n - kk) / 8) * H
    if n >= 829: roll = ease((n - 829) / 12) * H; nxt = True
    s = np.full((H, W), tb, np.float32)
    img, _ = N.sample('donut', s, dx=np.full((H, W), dx, np.float32), dy=np.full((H, W), dy - roll, np.float32))
    prev, _ = N.sample('donut', np.maximum(s - 0.8, 0)); img = img * 0.78 + prev * 0.22
    if roll > 0:   # rows above the frame line come from the next frame (or the next shot)
        top = YY < roll - 70; bar = (YY >= roll - 70) & (YY < roll)
        if nxt: o, _ = N.sample('stadium', np.full((H, W), 0.0, np.float32), dy=np.full((H, W), H - roll, np.float32))
        else: o, _ = N.sample('donut', s + 1.4, dy=np.full((H, W), H - roll, np.float32))
        img = np.where(top[..., None], o, img); img = np.where(bar[..., None], 0.02, img)
    x = np.clip((img - 0.5) * 1.18 + 0.52, 0, 1) ** np.array([0.95, 1.0, 1.08]) * np.array([1.05, 1.0, 0.92])
    hal = cv2.GaussianBlur(np.clip(x.mean(2) - 0.72, 0, 1), (0, 0), 9)[..., None] * np.array([0.8, 0.25, 0.1]); x = x + hal
    return finish(grade(x, 0.95), n, 0.035)
def halftone(img, n, gain=0.0, reg=(0, 0), cell=9.0, paper=np.array([0.95, 0.94, 0.9], np.float32)):
    """CMYK halftone print: four rotated screens, dot area from the separated ink amount; misregistration; dot gain."""
    v = cv2.GaussianBlur(img, (0, 0), cell * 0.35)
    lo, hi = np.percentile(v.mean(2), [2, 99.5]); v = np.clip((v - lo) / max(hi - lo, 1e-3), 0, 1) ** 0.7   # print exposure: the plate is made from a normalised positive
    c, m, y = 1 - v[..., 0], 1 - v[..., 1], 1 - v[..., 2]; k = np.minimum(np.minimum(c, m), y) * 0.6
    c, m, y = c - k, m - k, y - k
    out = np.ones((H, W, 3), np.float32) * paper
    inks = [(c, 15, np.array([0.0, 0.62, 0.86]), (reg[0], 0)), (m, 75, np.array([0.86, 0.1, 0.5]), (0, reg[1])), (y, 0, np.array([0.98, 0.88, 0.1]), (-reg[0], reg[1] * 0.5)), (k, 45, np.array([0.08, 0.08, 0.1]), (0, 0))]
    for amt, ang, col, (ox, oy) in inks:
        a = math.radians(ang); u = ((XX + ox) * math.cos(a) + (YY + oy) * math.sin(a)) / cell; w = (-(XX + ox) * math.sin(a) + (YY + oy) * math.cos(a)) / cell
        du, dw = u - np.round(u), w - np.round(w); d = np.sqrt(du * du + dw * dw)
        amt2 = np.clip(np.roll(np.roll(amt, int(oy), 0), int(ox), 1) + gain, 0, 1); r = np.sqrt(amt2 / math.pi) * 1.0
        cov = np.clip((r - d) * cell * 0.9 + 0.5, 0, 1)[..., None]
        out = out * (1 - cov) + out * col * cov
    return out
def s4_print(n):
    tb = 50 + (n - 841) * 0.5; img, _ = N.sample('stadium', np.full((H, W), tb, np.float32))
    gen = len(kicks_in(841, n + 1)); reg = (2 + 7 * bass(n), 1 + 5 * bass(n))
    gain = 0.03 * gen + (ease((n - 880) / 16) * 1.2 if n >= 880 else 0)   # ink spread floods the page
    out = halftone(img, n, gain, reg, cell=13.0)
    return finish(out, n, 0.01)
# ================================================================ S5 WORD (896-1222)
@functools.lru_cache(maxsize=1)
def letters():
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype('/mnt/skills/examples/canvas-design/canvas-fonts/Boldonse-Regular.ttf', 300)
    txt = 'ZINDAGI'; im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    widths = [f.getlength(ch) for ch in txt]; gap = 26; tot = sum(widths) + gap * (len(txt) - 1); x = (W - tot) / 2
    lab = np.zeros((H, W), np.int32); masks = []
    for i, ch in enumerate(txt):
        li = Image.new('L', (W, H), 0); ImageDraw.Draw(li).text((x, H / 2), ch, font=f, fill=255, anchor='lm')
        a = np.asarray(li, np.float32) / 255; masks.append(a); lab[a > 0.5] = i + 1; x += widths[i] + gap
    return np.array(masks), lab
def word_offsets(n):
    """per-letter time offset (frames). 896-1005: windows into the future, each letter its own moment;
    1005-1113: towers rising toward the camera (into the past); 1113-1150: sinking back; then opening to the next shot."""
    L = np.arange(7)
    if n < 1005: a = ease((n - 900) / 40); return a * (10 + (L - 3) * 11.0)
    if n < 1113: a = ease((n - 1005) / 30); fut = 10 + (L - 3) * 11.0; tower = -(18 + 5 * L); return fut * (1 - a) + tower * a
    a = ease((n - 1113) / 30); return (-(18 + 5 * L)) * (1 - a)
def tb_word(n): return 12 + (n - 896) * 0.3
def s5_flat(n):
    masks, lab = letters(); offs = word_offsets(n); tb = tb_word(n)
    s = np.full((H, W), tb, np.float32); inside = np.zeros((H, W), np.float32)
    for i in range(7): s = s + masks[i] * offs[i]; inside = np.maximum(inside, masks[i])
    img, _ = N.sample('chase', np.clip(s, 0, 92)); img = grade(img)
    edge = np.abs(cv2.Laplacian(inside, cv2.CV_32F));
    if n < 936:   # the flooded print recedes outside the letters
        a = ease((n - 896) / 40); ink = np.full_like(img, 0.07)
        out = halftone(img, n, gain=(1 - a) * 1.25, reg=(2, 1)); out = out * (1 - inside[..., None]) + img * inside[..., None]
        return finish(hairline(out, edge, 0.8), n)
    return finish(hairline(img, edge, 0.7), n)
def zsplat(R, t, Kf, P, col, near_size=2, spacing=2.0):
    """z-buffered point splats; each point's footprint covers its own projected grid spacing (no holes, no see-through moire)"""
    pc = P @ R.T + t; z = pc[:, 2]; ok = z > 5; uv = pc[ok] @ Kf.T; u = uv[:, 0] / uv[:, 2]; v = uv[:, 1] / uv[:, 2]; zz = z[ok]; cc = col[ok]
    order = np.argsort(-zz); u, v, zz, cc = u[order], v[order], zz[order], cc[order]
    fp = np.clip(np.ceil(spacing * Kf[0, 0] / zz * 1.15), near_size, 6).astype(int); off = fp // 2
    img = np.zeros((H, W, 3), np.float32) + 0.012; zb = np.full((H, W), np.inf, np.float32)
    u0 = np.round(u).astype(int) - off; v0 = np.round(v).astype(int) - off
    for dx in range(int(fp.max())):
        for dy in range(int(fp.max())):
            sel = (fp > dx) & (fp > dy); ui = u0[sel] + dx; vi = v0[sel] + dy; m = (ui >= 0) & (ui < W) & (vi >= 0) & (vi < H)
            idx = vi[m] * W + ui[m]; zs = zz[sel][m]; win = zs <= zb.ravel()[idx]
            zb.ravel()[idx[win]] = zs[win]; img.reshape(-1, 3)[idx[win]] = cc[sel][m][win]
    return img
@functools.lru_cache(maxsize=1)
def boundary_pts():
    masks, lab = letters(); out = []
    for i in range(7):
        m = (masks[i] > 0.5).astype(np.uint8); cs, _ = cv2.findContours(m, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in cs: out.append(np.c_[c[:, 0, :], np.full(len(c), i)])
    return np.vstack(out)
def cam_s5(n):
    zp = tb_word(n) * V3.TS          # the letter plane is the time plane tb: cameras are placed relative to it
    E0 = np.array([CX, CY, zp - 2200.0]); T0 = np.array([CX, CY, zp])
    keys = [(1005, E0, T0, 2200.0), (1042, np.array([-150.0, 1350.0, zp - 1450.0]), np.array([960.0, 540.0, zp - 250.0]), 1350.0),
            (1082, np.array([2150.0, 1150.0, zp - 1350.0]), np.array([960.0, 540.0, zp - 300.0]), 1300.0), (1113, E0, T0, 2200.0)]
    for (a, Ea, Ta, fa), (b, Eb, Tb, fb) in zip(keys, keys[1:]):
        if a <= n <= b: x = ease5((n - a) / (b - a)); return lerp(Ea, Eb, x), lerp(Ta, Tb, x), lerp(fa, fb, x)
    return E0, T0, 2200.0
def s5_relief(n):
    masks, lab = letters(); offs = word_offsets(n); tb = tb_word(n)
    st = 2; ys, xs = np.mgrid[0:H:st, 0:W:st]; li = lab[ys, xs] - 1
    s_xy = tb + np.where(li >= 0, offs[np.clip(li, 0, 6)], 0.0)
    v = N.V('chase'); ss = np.clip(s_xy, 0, 91.99); t0 = ss.astype(int); a = (ss - t0)[..., None]
    col = (v[t0, ys, xs].astype(np.float32) * (1 - a) + v[t0 + 1, ys, xs].astype(np.float32) * a) / 255
    P = np.stack([xs.ravel(), ys.ravel(), (s_xy * V3.TS).ravel()], 1).astype(np.float32); C = col.reshape(-1, 3)
    bp = boundary_pts(); walls, wc = [], []
    nl = int(max(2, np.abs(offs).max() * 3.0))
    for k in np.linspace(0, 1, nl)[1:-1]:   # walls of the towers: the block's interior along each letter edge
        tt = tb + offs[bp[:, 2]] * k; t0b = np.clip(tt, 0, 91.99).astype(int)
        walls.append(np.c_[bp[:, 0], bp[:, 1], tt * V3.TS]); wc.append(v[t0b, bp[:, 1], bp[:, 0]].astype(np.float32) / 255 * (0.85 + 0.15 * k))
    P = np.vstack([P] + walls); C = np.vstack([C] + wc)
    eye, tgt, f = cam_s5(n); R, t = V3.look_at(eye, tgt); img = zsplat(R, t, V3.K(f), P, grade(C[None])[0], 2)
    img = cv2.GaussianBlur(img, (0, 0), 0.6)
    return finish(img, n, 0.014)
def s5_open(n):
    """the letters sink back, then open into the final shot: inside the letters the causeway begins, and the
    letters swell until they are the whole frame."""
    masks, lab = letters(); inside = (masks.max(0) > 0.5).astype(np.uint8)
    tb = tb_word(n); offs = word_offsets(n); s = np.full((H, W), tb, np.float32)
    for i in range(7): s = s + masks[i] * offs[i]
    base, _ = N.sample('chase', np.clip(s, 0, 92)); base = grade(base)
    if n < 1150: return finish(hairline(base, np.abs(cv2.Laplacian(inside.astype(np.float32), cv2.CV_32F)), 0.7), n)
    grow = int(ease5((n - 1150) / 72) ** 1.3 * 900) + 1
    dist = cv2.distanceTransform((1 - inside).astype(np.uint8), cv2.DIST_L2, 5); m = (dist <= grow).astype(np.uint8)
    mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)[..., None]
    cw, _ = N.sample('causeway', np.full((H, W), 20 + (n - 1150) * 0.5, np.float32)); cw = grade(cw)
    out = base * (1 - mf) + cw * mf
    return finish(hairline(out, np.abs(cv2.Laplacian(m.astype(np.float32), cv2.CV_32F)), 0.75), n)
# ================================================================ S6 TIMELINE (1222-1380)
ORDER = ['causeway', 'rider', 'dust', 'chase', 'chicane', 'orbit', 'donut', 'stadium', 'chase', 'causeway']
@functools.lru_cache(maxsize=256)
def small_slice(name, t):
    v = N.V(name); T = v.shape[0]; t = min(max(t, 0), T - 1); return np.ascontiguousarray(v[int(t), ::3, ::3])
def s6(n):
    tbe = 20 + (n - 1150) * 0.5
    if n < 1266:
        img, _ = N.sample('causeway', np.full((H, W), tbe, np.float32)); return finish(grade(img), n)
    if n >= 1331:   # the bass returns: the film's first frame, with its fold
        if n < 1343: return s1(0)
        if n < 1350: return np.zeros((H, W, 3), np.float32)
        img = np.zeros((H, W, 3), np.float32); a = ease((n - 1350) / 8)
        sx.stamp(img, sx.text_mask('NOW IS A SURFACE', 'InstrumentSans-Regular.ttf', 54, 10), CX, CY - 12, (0.93, 0.92, 0.9), a)
        sx.stamp(img, sx.text_mask('zindagi meri dance dance', 'InstrumentSerif-Italic.ttf', 34), CX, CY + 52, (0.6, 0.6, 0.6), a * 0.9)
        return img
    # pull back to the whole film: ten blocks side by side, one surface slicing all of them at once
    u = (n - 1266) / 65; gap = 260.0
    origins = [np.array([i * (W + gap) - 9 * (W + gap), 0.0, 0.0]) for i in range(10)]
    cur = origins[-1]; E0 = np.array([cur[0] + CX, CY, tbe * V3.TS - 2200]); T0 = np.array([cur[0] + CX, CY, tbe * V3.TS])
    E1 = np.array([cur[0] + 2300, -1500.0, -2600.0]); T1 = np.array([cur[0] - 3.0 * (W + gap), 540.0, 700.0])
    a = ease5(min(1, u / 0.55)); eye = lerp(E0, E1, a); tgt = lerp(T0, T1, a); f = lerp(2200.0, 1250.0, a)
    R, t = V3.look_at(eye, tgt); Kf = V3.K(f)
    sweep = 0 if u < 0.45 else ease((u - 0.45) / 0.55) * 128
    img = np.zeros((H, W, 3), np.float32) + 0.012
    order = sorted(range(10), key=lambda i: -np.linalg.norm(eye - (origins[i] + np.array([CX, CY, 600]))))
    for i in order:
        name = ORDER[i]; T = N.V(name).shape[0]
        zf = tbe if i == 9 and u < 0.45 else min(sweep, T - 2)
        fr = cv2.resize(small_slice(name, round(zf)), (W, H), interpolation=cv2.INTER_LINEAR)
        img = V3.block(img, name, R, t, Kf, origin=origins[i], z_from=zf, front=fr, side_alpha=0.92, edges=0.25)
    return finish(img, n, 0.012)
# ================================================================ dispatch
def frame(n):
    if n < 217: return s1(n)
    if n < 434: return s2(n)
    if n < 678: return s3(n)
    if n < 732: return s4_tape(n)
    if n < 787: return s4_crt(n)
    if n < 841: return s4_film(n)
    if n < 896: return s4_print(n)
    if n < 1005: return s5_flat(n)
    if n < 1113: return s5_relief(n)
    if n < 1222: return s5_open(n)
    return s6(n)
if __name__ == '__main__':
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF - 1)
    sx.render('/home/user/video-editing/now/build/frames', range(a, b + 1), frame)
