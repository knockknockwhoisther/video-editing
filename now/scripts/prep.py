"""Subject data: (1) rider centre per frame of block 'rider' (from the NATIVE RESOLUTION roto, extrapolated at the
ends); (2) car mask through block 'chase': around the tracked position, pixels that differ in colour from the local
road (median of a ring around the car) are car. Saved to analysis/subjects.npz."""
import numpy as np, cv2, json, glob, sys
import vol
R = '/home/user/video-editing'
# rider
cs = {}
for p in glob.glob(f'{R}/should_not_exist/native_resolution/build/masks/rider_S12/*.png'):
    f = int(p[-9:-4]); m = cv2.imread(p, 0); ys, xs = np.nonzero(m > 127)
    if len(xs): cs[f] = (xs.mean(), ys.mean())
ks = sorted(cs); a, b = vol.SHOTS['rider']; rid = []
for f in range(a, b + 1):
    if f in cs: rid.append(cs[f])
    elif f < ks[0]: (x0, y0), (x1, y1) = cs[ks[0]], cs[ks[4]]; k = (ks[0] - f) / 4; rid.append((x0 - (x1 - x0) * k, y0 - (y1 - y0) * k))
    else: (x0, y0), (x1, y1) = cs[ks[-5]], cs[ks[-1]]; k = (f - ks[-1]) / 4; rid.append((x1 + (x1 - x0) * k, y1 + (y1 - y0) * k))
rid = np.array(rid, np.float32)
# car in chase
tr = json.load(open(f'{R}/fpv_stress_test/analysis/tracks.json'))['car_S17']; tk = sorted(int(k) for k in tr)
a, b = vol.SHOTS['chase']; V = vol.load('chase'); masks = np.zeros((b - a + 1, 540, 960), np.uint8); cpos = []
for i, f in enumerate(range(a, b + 1)):
    ff = min(max(f, tk[0]), tk[-1]); x, y = tr[str(ff)]
    if f < tk[0]: x2, y2 = tr[str(tk[0] + 6)]; x, y = x - (x2 - x) * (tk[0] - f) / 6, y - (y2 - y) * (tk[0] - f) / 6
    if f > tk[-1]: x2, y2 = tr[str(tk[-1] - 6)]; x, y = x + (x - x2) * (f - tk[-1]) / 6, y + (y - y2) * (f - tk[-1]) / 6
    cpos.append((x, y)); im = V[i].astype(np.float32) / 255
    rad = 70 if f < 1085 else (110 if f < 1100 else 170)
    x0, y0, x1, y1 = int(max(0, x - rad)), int(max(0, y - rad)), int(min(1920, x + rad)), int(min(1080, y + rad))
    win = im[y0:y1, x0:x1]; yy, xx = np.mgrid[y0:y1, x0:x1]; r = np.hypot(xx - x, yy - y)
    ring = win[(r > rad * 0.85) & (r < rad)]; bg = np.median(ring, 0) if len(ring) else win.mean((0, 1))
    d = np.linalg.norm(win - bg, axis=2); hsv = cv2.cvtColor(win, cv2.COLOR_RGB2HSV)
    m = ((d > 0.22) | ((hsv[..., 1] > 0.45) & (hsv[..., 2] > 0.25))) & (r < rad * 0.8)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n_, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n_ > 1: m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    full = np.zeros((1080, 1920), np.uint8); full[y0:y1, x0:x1] = m; masks[i] = cv2.resize(full, (960, 540), interpolation=cv2.INTER_NEAREST)
np.savez_compressed(f'{R}/now/analysis/subjects.npz', rider=rid, car=masks, carpos=np.array(cpos, np.float32))
sheet = []
for i in (0, 30, 60, 80, 92):
    im = (V[i]).copy(); m = cv2.resize(masks[i], (1920, 1080), interpolation=cv2.INTER_NEAREST); im[m == 0] = (im[m == 0] * 0.3).astype(np.uint8); sheet.append(cv2.resize(im, (384, 216)))
cv2.imwrite('/tmp/claude-0/s/585039665907/scratchpad/now_car.jpg', np.hstack(sheet)[:, :, ::-1]); print('rider', rid[[0, 30, 60]], 'car px', [int(m.sum()) for m in masks[::15]])
