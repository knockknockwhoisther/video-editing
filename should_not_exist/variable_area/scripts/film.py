"""VARIABLE AREA picture: silver black-and-white, the silhouette read as an amber line (it is the song's EQ curve),
frequency marks along the bottom, and at the left edge the live variable-area soundtrack of what you hear, printed as
on a 35 mm print. Last phrase: the song's own waveform printed along the car's racing line on the ground."""
import numpy as np, cv2, json, math
import common_va as C; sx = C.sx
B = '/home/user/video-editing/should_not_exist/variable_area/build'
ENV = np.load(f'{B}/env.npy'); ENV = ENV / np.percentile(ENV, 99.5)
AMBER = np.array([1.0, 0.62, 0.18], np.float32)
GH = {int(k): np.array(v) for k, v in json.load(open('/home/user/video-editing/fpv_stress_test/analysis/ground_H.json'))['S17'].items()}
TR = json.load(open('/home/user/video-editing/fpv_stress_test/analysis/tracks.json'))['car_S17']
def silver(im):
    g = im @ np.array([0.30, 0.59, 0.11], np.float32); g = np.clip((g - 0.45) * 1.35 + 0.47, 0, 1) ** 1.1
    return np.stack([g * 0.98, g * 0.99, g], -1)
def env_at(t): return float(ENV[min(len(ENV) - 1, max(0, int(t * sx.SR)))])
def track_band(img, n, x0=40, w=110):
    """35 mm-style bilateral variable-area track: each image row is a moment of audio; the print moves upward."""
    t_now = n / sx.FPS; rows = np.arange(sx.H); tt = t_now + (rows - sx.H / 2) / sx.H * 0.5
    idx = np.clip((tt * sx.SR).astype(int), 0, len(ENV) - 1)
    a = np.array([ENV[max(0, i - 200):i + 200].max() for i in idx]) * (w / 2 - 4)
    band = np.zeros((sx.H, w, 3), np.float32); xs = np.abs(np.arange(w) - w / 2)[None, :]
    band[:] = (xs < a[:, None])[..., None] * np.array([0.95, 0.94, 0.9])
    img[:, x0:x0 + w] = band; cv2.line(img, (x0 + w // 2 - 60, sx.H // 2), (x0 + w // 2 + 60, sx.H // 2), tuple(AMBER.tolist()), 2)   # the reading slit
    return img
def eq_line(img, n, a=1.0):
    p = C.profile(n); pts = np.stack([np.arange(1920), (1 - p) * 1080], 1).astype(np.int32)
    ov = np.zeros((sx.H, sx.W), np.float32); cv2.polylines(ov, [pts], False, 1.0, 3, cv2.LINE_AA)
    glow = cv2.GaussianBlur(ov, (0, 0), 6) * 0.6
    img = img * (1 - ov[..., None] * a) + AMBER * (ov[..., None] * a) + AMBER * glow[..., None] * a
    for hz, lab in ((250, '250'), (1000, '1k'), (4000, '4k'), (12000, '12k')):
        x = int(1919 * math.log(hz / 40) / math.log(16000 / 40)); cv2.line(img, (x, 1040), (x, 1062), tuple(AMBER.tolist()), 2)
        sx.stamp(img, sx.text_mask(lab + ' Hz', 'GeistMono-Regular.ttf', 22), x + 8, 1052, AMBER, 0.9 * a, 'lm')
    return img
def printed(img, n, loc):
    """the song's waveform printed along the racing line in ground-plane space; an amber bar plays it back."""
    sf = 1026 + loc * 0.65; f = int(min(max(sf, 1031), 1096)); H = GH[f]
    ref = []
    for k in range(1030, 1101):
        p = np.float32([[TR[str(k)]]]); ref.append(cv2.perspectiveTransform(p, np.linalg.inv(GH[k]))[0, 0])
    ref = np.array(ref); ref = np.stack([np.convolve(np.pad(ref[:, i], 6, mode='edge'), np.ones(13) / 13, 'valid') for i in range(2)], 1)
    L = len(ref); tang = np.gradient(ref, axis=0); tang /= np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9; nrm = np.stack([-tang[:, 1], tang[:, 0]], 1)
    t_start = 435 / sx.FPS; span = 108 / sx.FPS
    amps = np.array([max(ENV[max(0, int((t_start + span * i / L) * sx.SR) - 600):int((t_start + span * i / L) * sx.SR) + 600].max(), 0.02) for i in range(L)])
    up_ = ref + nrm * (amps[:, None] * 38); dn_ = ref - nrm * (amps[:, None] * 38)
    poly = np.vstack([up_, dn_[::-1]]).astype(np.float32)
    q = cv2.perspectiveTransform(poly[None], H)[0]
    m = np.zeros((sx.H, sx.W), np.float32); cv2.fillPoly(m, [q.astype(np.int32)], 1.0, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None] * 0.85
    img = img * (1 - m) + np.array([0.96, 0.95, 0.9]) * m
    k = int(min(L - 1, loc / 108 * L)); bar = cv2.perspectiveTransform(np.float32([[ref[k] + nrm[k] * 60, ref[k] - nrm[k] * 60]]), H)[0]
    cv2.line(img, tuple(bar[0].astype(int)), tuple(bar[1].astype(int)), tuple(AMBER.tolist()), 5, cv2.LINE_AA)
    return img
def frame(n):
    s = C.shot(n)
    if s is None:
        img = np.zeros((sx.H, sx.W, 3), np.float32)
        if n < 27:   # the flat horizon draws outwards from the centre
            w = int(960 * sx.ease(n / 20)); y = int((1 - 0.34) * 1080); cv2.line(img, (960 - w, y), (960 + w, y), tuple(AMBER.tolist()), 3, cv2.LINE_AA)
            img = img + cv2.GaussianBlur(img, (0, 0), 6) * 0.6
        else:        # the slit closes
            a = 1 - sx.ease((n - 543) / 12); y = int((1 - 0.34) * 1080); w = int(960 * a); cv2.line(img, (960 - w, y), (960 + w, y), tuple(AMBER.tolist()), 3, cv2.LINE_AA)
        return sx.grain(track_band(img, n), n, 0.02, 2)
    a, b, sf = s; f0 = int(sf); w = sf - f0
    im = sx.src(f0) * (1 - w) + sx.src(f0 + 1) * w; img = silver(im)
    if a == 435: img = printed(img, n, n - a)
    else: img = eq_line(img, n)
    img = track_band(img, n)
    return np.clip(sx.grain(img, n, 0.03, 2), 0, 1)
if __name__ == '__main__': sx.render(f'{B}/frames', range(C.N), frame)
