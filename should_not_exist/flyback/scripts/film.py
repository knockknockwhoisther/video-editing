"""FLYBACK prototype: one television, slowed so the electron beam's drawing is visible. Each field the beam draws
is the same car chase in a different decade's broadcast look; the seam between eras is the beam itself.
Song 1:56.4-2:21.55 (the TV switches on in the bass break; switching it off cuts the song). CRT is simulated."""
import numpy as np, cv2, sys, math, functools
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
B = '/home/user/video-editing/should_not_exist/flyback/build'
T0, OFF_T = 116.40, 141.55
BEAT = 4.53 / 8; RET = 118.90 - T0                      # bass returns 2.5 s in
F_ON, F_IGN, F_OFF = 12, sx.fr(RET), sx.fr(OFF_T - T0)
N = F_OFF + 60
LW, LH = 640, 480                                          # 480 visible lines

# ------------------------------------------------------------------ fields (start frame, duration frames)
FIELDS = []
f = F_IGN; FIELDS.append((f, 48)); f += 48
while f < F_OFF:
    t = f / sx.FPS                                        # absolute film time; phrases at 7.03, 11.56, 16.09, 20.62
    d = 13.57 if t < 11.56 else (27.14 if t < 16.09 else (13.57 if t < 20.62 else 6.79))
    FIELDS.append((f, d)); f += d
ERAS = ['1958', '1974', '1987', '1996', '2026']
def field_at(n):
    k = max(i for i, (s, d) in enumerate(FIELDS) if s <= n) if n >= FIELDS[0][0] else -1
    return k

# ------------------------------------------------------------------ era treatments (640x480 content)
def crop43(img): x0 = (img.shape[1] - img.shape[0] * 4 // 3) // 2; return cv2.resize(img[:, x0:x0 + img.shape[0] * 4 // 3], (LW, LH), interpolation=cv2.INTER_AREA)
@functools.lru_cache(maxsize=64)
def era_img(era, sf):
    im = crop43(sx.src(sf)); rng = np.random.default_rng(int(sf) * 7 + ERAS.index(era))
    if era == '1958':
        g = im @ np.array([0.3, 0.59, 0.11], np.float32); g = cv2.GaussianBlur(g, (0, 0), 1.6); g = np.clip((g - 0.5) * 1.35 + 0.52, 0, 1)
        g += rng.standard_normal(g.shape).astype(np.float32) * 0.05; im = np.stack([g * 0.97, g * 0.98, g * 1.0], -1)
    elif era == '1974':
        im = cv2.GaussianBlur(im, (0, 0), 1.1); im = np.clip((im - 0.5) * 1.1 + 0.5, 0, 1) * np.array([1.08, 0.98, 0.84]); hsv = cv2.cvtColor(im.astype(np.float32), cv2.COLOR_RGB2HSV); hsv[..., 1] *= 1.35; im = cv2.cvtColor(np.clip(hsv, 0, [360, 1, 1]).astype(np.float32), cv2.COLOR_HSV2RGB)
        ycc = cv2.cvtColor(im, cv2.COLOR_RGB2YCrCb); ycc[..., 1:] = cv2.blur(ycc[..., 1:], (9, 1)); im = cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB)
    elif era == '1987':
        ycc = cv2.cvtColor(im, cv2.COLOR_RGB2YCrCb); ycc[..., 0] = cv2.GaussianBlur(ycc[..., 0], (0, 0), 1.0)
        ch = cv2.resize(cv2.resize(ycc[..., 1:], (LW // 6, LH)), (LW, LH)); ycc[..., 1:] = (np.roll(ch, 4, axis=1) - 0.5) * 0.8 + 0.5
        im = np.clip(cv2.cvtColor(ycc, cv2.COLOR_YCrCb2RGB), 0, 1); im = im * 0.9 + 0.06
        y0 = int(rng.uniform(380, 470)); im[y0:y0 + 8] = np.roll(im[y0:y0 + 8], int(rng.uniform(8, 30)), axis=1) * 1.1   # tracking tear
        im += rng.standard_normal((LH, 1, 1)).astype(np.float32) * 0.02
    elif era == '1996':
        im = cv2.GaussianBlur(im, (0, 0), 0.7) * np.array([0.98, 1.0, 1.06]); im = np.clip(im * 1.05, 0, 1)
        im += rng.standard_normal(im.shape).astype(np.float32) * 0.025
        lab = sx.text_mask('MAR 14 1996', 'GeistMono-Regular.ttf', 24); sx.stamp(im, lab, LW - 40, LH - 34, (1.0, 0.62, 0.2), 1.0, 'rm')
    else:
        im = np.clip((im - 0.5) * 1.06 + 0.5, 0, 1)
    return np.clip(im, 0, 1).astype(np.float32)
def field_content(k, n):
    era = ERAS[k % 5] if k > 0 else '1958'
    sf = 1026 + (n - F_IGN) * 0.33 if k > 0 else 60      # the same top-down chase, slowed, passing through decades
    return era_img(era, int(min(sf, 1112)))

# ------------------------------------------------------------------ phosphor field state at frame n (480 lines)
TAU = 0.55
def screen_content(n):
    k = field_at(n)
    if k < 0: return np.zeros((LH, LW, 3), np.float32), None
    s, d = FIELDS[k]; yb = (n - s) / d * LH                 # beam line
    cur = field_content(k, n); prev = field_content(k - 1, n) if k >= 1 else np.zeros_like(cur)
    lines = np.arange(LH)
    age = np.where(lines < yb, (yb - lines) / LH, (yb + LH - lines) / LH)   # in fields since written
    if k == 0: age = np.where(lines < yb, age, 99)
    bright = np.exp(-age * d / sx.FPS / TAU * 0.6)[:, None, None]
    img = np.where((lines < yb)[:, None, None], cur, prev) * bright
    return img, yb

# ------------------------------------------------------------------ CRT rendering at the final pixel scale
def zoom_at(n):
    keys = [(0, 0.82), (F_IGN, 1.0), (sx.fr(11.0), 1.1), (sx.fr(12.3), 3.6), (sx.fr(15.4), 3.6), (sx.fr(16.2), 1.2), (F_OFF, 1.15), (F_OFF + 20, 1.15), (N, 2.4)]
    for (a, za), (b, zb) in zip(keys, keys[1:]):
        if a <= n <= b: return za + (zb - za) * sx.ease((n - a) / max(1, b - a))
    return keys[-1][1]
def degauss(n):
    t = (n - F_ON - 2) / sx.FPS
    if t < 0 or t > 2.6: return None
    rng = np.random.default_rng(1); base = [cv2.resize(rng.standard_normal((4, 5)).astype(np.float32), (LW, LH), interpolation=cv2.INTER_CUBIC) for _ in range(3)]
    ang = t * 5.0; amp = math.exp(-t * 1.4) * (0.5 + 0.5 * math.cos(t * 19))
    M = cv2.getRotationMatrix2D((LW / 2, LH / 2), math.degrees(ang), 1.2)
    col = np.stack([cv2.warpAffine(b, M, (LW, LH), borderMode=cv2.BORDER_REFLECT) for b in base], -1)
    return np.clip(col * 0.45 * amp + 0.04 * amp, 0, 1)
def magnet(img, n):
    t0 = sx.fr(16.09); t = (n - t0) / sx.FPS
    if t < 0: return img
    s = math.sin(min(1, t / 2.5) * math.pi) if t < 2.5 else 0
    out = img
    if s > 0:
        yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32); cx, cy = LW * 0.68, LH * 0.42
        dx, dy = xx - cx, yy - cy; r = np.sqrt(dx * dx + dy * dy) + 1
        a = s * 2.2 * np.exp(-r / 170)
        mx = cx + dx * np.cos(a) - dy * np.sin(a); my = cy + dx * np.sin(a) + dy * np.cos(a)
        out = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    stain = min(1, t / 1.2) * 0.35                          # purity stain stays afterwards
    yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32); blob = np.exp(-(((xx - LW * 0.78) / 150) ** 2 + ((yy - LH * 0.3) / 120) ** 2))[..., None]
    return out * (1 - blob * stain) + out * blob * stain * np.array([1.4, 0.55, 1.25])
WORDS = ['ZINDAGI', 'MERI', 'DANCE', 'DANCE', 'MIAMI', '1958', '1974', '1987', '1996', '2026']
def crt(n):
    z = zoom_at(n); Sh = int(860 * z); Sw = int(Sh * 4 / 3)
    content, yb = screen_content(n)
    dg = degauss(n)
    if dg is not None: content = np.maximum(content, dg)
    if n >= F_OFF:                                           # switch-off: collapse to a line, then a dot
        t = n - F_OFF; img = cv2.resize(content, (LW, LH))
        sy = max(0.004, 1 - t / 6); sxx = 1.0 if t < 6 else max(0.004, 1 - (t - 6) / 6)
        small = cv2.resize(img, (max(1, int(LW * sxx)), max(1, int(LH * sy))), interpolation=cv2.INTER_AREA)
        content = np.zeros_like(img); h_, w_ = small.shape[:2]; y0, x0 = (LH - h_) // 2, (LW - w_) // 2
        content[y0:y0 + h_, x0:x0 + w_] = small * (1 + 2.5 * min(1, t / 6))
        if t >= 12:
            g = math.exp(-(t - 12) / 16); dot = np.zeros((LH, LW), np.float32); cv2.circle(dot, (LW // 2, LH // 2), 3, 1.0, -1, cv2.LINE_AA)
            content = np.stack([cv2.GaussianBlur(dot, (0, 0), 2.5)] * 3, -1) * 3 * g
        yb = None
    content = magnet(content, n) if n < F_OFF else content
    # beam spot + visible flyback in the 3rd phrase
    up = cv2.resize(content, (Sw, Sh), interpolation=cv2.INTER_LINEAR)
    if yb is not None and yb < LH:
        ys = int(yb / LH * Sh); xs = int(((yb * 37.0) % 1.0) * Sw)
        cv2.line(up, (max(0, xs - 120), ys), (xs, ys), (1.6, 1.6, 1.6), max(1, int(Sh / LH)), cv2.LINE_AA)
        cv2.circle(up, (xs, ys), max(2, int(Sh / LH * 1.5)), (3, 3, 3), -1, cv2.LINE_AA)
    t_rel = n / sx.FPS
    if 11.56 <= t_rel < 16.09 and yb is not None:
        ov = np.zeros((Sh, Sw), np.float32); lp = Sh / LH
        for j in range(6):
            l = int(yb) - j * 18
            if l < 1: continue
            a = 0.85 * (1 - j / 6); cv2.line(ov, (Sw - 4, int(l * lp)), (4, int((l + 1) * lp)), a, 1, cv2.LINE_AA)
            w = WORDS[(int(yb) // 18 - j) % len(WORDS)]; m = sx.text_mask(w, 'GeistMono-Regular.ttf', max(12, int(lp * 9)))
            sx.stamp(up, m, Sw * 0.5, (l + 0.5) * lp - lp * 4, (0.75, 1.0, 0.85), a * 0.9)
        up = up + ov[..., None] * 0.6
    bloom = cv2.GaussianBlur(cv2.resize(up, (Sw // 4, Sh // 4)), (0, 0), 6); up = up + cv2.resize(bloom, (Sw, Sh)) * 0.55
    # barrel curvature + rounded corners
    yy, xx = np.mgrid[0:Sh, 0:Sw].astype(np.float32); u = (xx / Sw - 0.5) * 2; v = (yy / Sh - 0.5) * 2; r2 = u * u + v * v
    k = 0.06; mapx = ((u * (1 + k * r2)) / 2 + 0.5) * Sw; mapy = ((v * (1 + k * r2)) / 2 + 0.5) * Sh
    up = cv2.remap(up, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    lp = Sh / LH; ks = float(np.clip((lp - 5.0) / 1.5, 0, 1))
    if ks > 0:   # scanlines and aperture-grille stripes, computed in tube coordinates after the warp (no aliasing)
        ly = (mapy / lp) % 1.0; scan = 0.25 + 0.75 * np.exp(-((ly - 0.5) / 0.30) ** 2)
        pitch = Sw / LW / 3; ph = (mapx / pitch).astype(np.int64) % 3; grille = np.eye(3, dtype=np.float32)[ph] * 2.0 + 0.15
        up = up * (1 - ks + ks * scan[..., None] * grille)
    edge = np.clip((1 - np.maximum(np.abs(u * (1 + k * r2)), np.abs(v * (1 + k * r2)))) * 40, 0, 1)[..., None]
    glass = 0.035 * np.exp(-((u + 0.45) ** 2 + (v + 0.55) ** 2) * 2)[..., None]   # faint room reflection on the glass
    scr = up * edge + glass * (1 if n < F_OFF + 50 else 0.3)
    # place in a dark room, crop to frame
    out = np.zeros((sx.H, sx.W, 3), np.float32); cx, cy = sx.W // 2, sx.H // 2
    x0, y0 = cx - Sw // 2, cy - Sh // 2
    if z > 1.5: x0 += int((z - 1.5) * 260); y0 += int((z - 1.5) * 120)   # macro: frame the right half where the flyback words run
    xa, ya, xb, yb2 = max(0, x0), max(0, y0), min(sx.W, x0 + Sw), min(sx.H, y0 + Sh)
    out[ya:yb2, xa:xb] = scr[ya - y0:yb2 - y0, xa - x0:xb - x0]
    spill = cv2.GaussianBlur(cv2.resize(out, (sx.W // 8, sx.H // 8)), (0, 0), 14); out = out + cv2.resize(spill, (sx.W, sx.H)) * 0.35 * (1 - edge.mean())
    return sx.grain(out, n, 0.012)
frame = crt
if __name__ == '__main__': sx.render(f'{B}/frames', range(N), frame)
