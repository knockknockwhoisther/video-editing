"""[SOUND OF] prototype: a film written only in closed captions. Song 1:30.58-1:53.23, then true silence.
Images and sound obey the captions: literally, then ambiguously, then late; finally [NO AUDIO]."""
import numpy as np, cv2, sys, math
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); sys.path.insert(0, '/home/user/video-editing/should_not_exist/sound_of/scripts')
import sx, cc
B = '/home/user/video-editing/should_not_exist/sound_of/build'
T0, CUT = 90.58, 113.23
BEAT = 4.53 / 8
def bf(k): return sx.fr(k * BEAT)                     # frame of beat k
N = sx.fr(CUT - T0) + 72                              # + 3 s of silence
SEG = [  # (start_beat, end_beat, caption, colour, picture)
    (0, 4, '[♪ UPBEAT DISCO MUSIC ♪]', (1, 1, 1), None),
    (4, 8, '[ENGINE REVS]', (1, 1, 1), ('src', 58, 1.0)),
    (8, 12, '[TIRES SCREECHING]', (1, 1, 1), ('src', 140, 0.8)),
    (12, 16, '[WATER SPLASHING]', (1, 1, 1), ('src', 650, 1.0)),
    (16, 20, '[♪ SINGING IN HINDI ♪]', (1, 1, 0.2), ('src', 862, 1.0)),
    (20, 24, '[INDISTINCT CHATTER]', (1, 1, 1), ('chatter', 880, 0.6)),
    (24, 32, '[RAIN]', (0.3, 1, 1), ('rain', 1200, 0.9)),
    (32, 40, '[GLASS SHATTERS]', (1, 1, 1), ('shatter', 1030, 1.0)),
]
def look(img):   # flat, contemporary, documentary Rec.709: a touch of contrast, no stylised grade
    return np.clip((img - 0.5) * 1.08 + 0.5, 0, 1)
GL = ' .:-=+*#%@'
def chatter(img, n):
    """the picture resolved only to the caption grid: every cell is a caption box holding one glyph chosen by brightness."""
    out = np.zeros_like(img); small = cv2.resize(img, (cc.COLS, cc.ROWS), interpolation=cv2.INTER_AREA)
    lo, hi = np.percentile(small.mean(2), [5, 95]); small = np.clip((small - lo) / max(1e-3, hi - lo), 0, 1)
    rng = np.random.default_rng(n // 3)
    for r in range(cc.ROWS):
        for c in range(cc.COLS):
            col = small[r, c]; lum = float(col.mean())
            k = int(min(len(GL) - 1, max(0, lum * len(GL) + rng.uniform(-0.8, 0.8))))
            cc.draw_line(out, GL[k], r, col=c, col_fg=np.clip(col * 1.3, 0, 1))
    return out
def rain(img, loc):
    """roll-up [RAIN]: each new line pushes the previous one up; past mid-frame its letters fall back down as rain."""
    out = img.copy(); rng = np.random.default_rng(5)
    lines = loc // 6 + 1
    for i in range(lines):
        age = loc - i * 6; y_off = -age * 9.0                       # rolls up
        if age < 26:
            cc.draw_line(out, '[RAIN]', 13, x_off=rng.uniform(-500, 500), y_off=y_off, col_fg=(0.3, 1, 1))
        else:   # detached: letters fall as drops
            x_c = rng.uniform(-500, 500)
            for j, ch in enumerate('[RAIN]'):
                t = age - 26; xx = cc.X0 + (cc.COLS - 6) // 2 * cc.CW + j * cc.CW + x_c + rng.uniform(-40, 40)
                yy = cc.Y0 + 13 * cc.CH - 26 * 9.0 + 0.9 * t * t + rng.uniform(0, 30) * t
                if yy > cc.H: continue
                g = cc.glyph(ch); a = 0.85
                xi, yi = int(xx), int(yy)
                if 0 <= xi < cc.W - cc.CW and 0 <= yi < cc.H - cc.CH:
                    sub = out[yi + 2:yi + cc.CH, xi:xi + cc.CW]; gg = g[..., None] * a
                    out[yi + 2:yi + cc.CH, xi:xi + cc.CW] = sub * (1 - gg) + np.array([0.75, 0.95, 1.0]) * gg
    return out
def shatter(img, loc):
    """the glass shatters 2 s after its caption: the picture breaks into caption-cell shards that fall away."""
    t = loc - sx.fr(2.0)
    if t < 0: return img
    out = np.zeros_like(img); rng = np.random.default_rng(9)
    for r in range(0, cc.H, cc.CH):
        for c in range(0, cc.W, cc.CW):
            vx, vy, sp = rng.uniform(-6, 6), rng.uniform(-10, 2), rng.uniform(-14, 14); d = rng.uniform(0, 4)
            tt = max(0, t - d); x = c + vx * tt; y = r + vy * tt + 1.6 * tt * tt
            tile = img[r:r + cc.CH, c:c + cc.CW]
            if tt > 0:
                M = cv2.getRotationMatrix2D((tile.shape[1] / 2, tile.shape[0] / 2), sp * tt, 1.0)
                tile = cv2.warpAffine(tile, M, (tile.shape[1], tile.shape[0]))
            xi, yi = int(x), int(y)
            if -cc.CW < xi < cc.W and -cc.CH < yi < cc.H:
                xa, ya = max(0, xi), max(0, yi); xb, yb = min(cc.W, xi + tile.shape[1]), min(cc.H, yi + tile.shape[0])
                out[ya:yb, xa:xb] = tile[ya - yi:yb - yi, xa - xi:xb - xi]
    return out
def frame(n):
    end_song = sx.fr(CUT - T0)
    if n >= end_song:
        img = np.zeros((sx.H, sx.W, 3), np.float32)
        cc.draw_line(img, '[NO AUDIO]', 13)
        if n >= end_song + 34: cc.draw_line(img, '[SILENCE CONTINUES]', 14)
        return img
    for b0, b1, cap, col, pic in SEG:
        f0, f1 = bf(b0), bf(b1)
        if f0 <= n < f1:
            loc = n - f0; img = np.zeros((sx.H, sx.W, 3), np.float32)
            if pic:
                kind, s0, sp = pic; base = look(sx.src(min(s0 + loc * sp, 1279)))
                img = {'src': lambda: base, 'chatter': lambda: chatter(base, n), 'rain': lambda: rain(base, loc), 'shatter': lambda: shatter(base, loc)}[kind]()
            row = 13
            # paint-on for the first caption, pop-on for the rest
            chars = loc / 1.0 if b0 == 0 else None
            if kind_is(pic, 'rain'): return sx.grain(img, n, 0.012)
            cc.draw_line(img, cap, row, col_fg=col, chars=chars)
            return sx.grain(img, n, 0.012)
    return np.zeros((sx.H, sx.W, 3), np.float32)
def kind_is(pic, k): return pic is not None and pic[0] == k
if __name__ == '__main__':
    sx.render(f'{B}/frames', range(N), frame)
