"""Object tracking for notation attachment. Hybrid: template matching (normalised cross-correlation)
in a search window, with a slowly-updated template; positions in 1920x1080 space, saved to analysis/tracks.json.
Seeds were read from labelled grid frames (see analysis notes)."""
import cv2, numpy as np, json, os
R = '/home/user/video-editing/fpv_stress_test'
JOBS = {   # name: (seed frame, (x, y), template half-size, first, last, search radius)
    'wheel_S04': (176, (400, 460), 70, 176, 212, 90),
    'car_S15':   (935, (930, 500), 70, 895, 945, 110),
    'car_S17':   (1070, (985, 475), 60, 1020, 1112, 120),
}
def gray(f): return cv2.cvtColor(cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'), cv2.COLOR_BGR2GRAY)
out = json.load(open(f'{R}/analysis/tracks.json')) if os.path.exists(f'{R}/analysis/tracks.json') else {}
sheet = []
for name, (sf, (x, y), hs, a, b, sr) in JOBS.items():
    pos = {sf: (float(x), float(y))}
    for direction in (1, -1):
        g0 = gray(sf); T = g0[y - hs:y + hs, x - hs:x + hs].astype(np.float32); cx, cy = x, y
        f = sf + direction
        while a <= f <= b:
            g = gray(f)
            x0, y0 = int(max(0, cx - hs - sr)), int(max(0, cy - hs - sr))
            x1, y1 = int(min(1920, cx + hs + sr)), int(min(1080, cy + hs + sr))
            win = g[y0:y1, x0:x1].astype(np.float32)
            if win.shape[0] <= T.shape[0] or win.shape[1] <= T.shape[1]: break
            res = cv2.matchTemplate(win, T, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(res)
            nx, ny = x0 + ml[0] + hs, y0 + ml[1] + hs
            cx, cy = nx, ny; pos[f] = (float(cx), float(cy))
            Tn = g[int(cy) - hs:int(cy) + hs, int(cx) - hs:int(cx) + hs].astype(np.float32)
            if Tn.shape == T.shape: T = 0.7 * T + 0.3 * Tn
            f += direction
    ks = sorted(pos); P = np.array([pos[k] for k in ks])
    # light temporal smoothing (keeps attachment, removes jitter)
    Ps = np.vstack([np.convolve(np.pad(P[:, i], 2, mode='edge'), np.ones(5) / 5, mode='valid') for i in range(2)]).T
    out[name] = {str(k): [round(float(p[0]), 1), round(float(p[1]), 1)] for k, p in zip(ks, Ps)}
    vis = cv2.imread(f'{R}/cache/src1k/f{ks[len(ks) // 2]:05d}.jpg')
    for k, p in zip(ks, Ps):
        cv2.circle(vis, (int(p[0]), int(p[1])), 5, (0, 0, 255), -1)
    for k in ks[::max(1, len(ks) // 6)]:
        im = cv2.imread(f'{R}/cache/src1k/f{k:05d}.jpg'); p = out[name][str(k)]
        cv2.circle(im, (int(p[0]), int(p[1])), 40, (0, 0, 255), 4); cv2.putText(im, f'{name} f{k}', (30, 60), 0, 1.5, (0, 255, 255), 3)
        sheet.append(cv2.resize(im, (480, 270)))
    print(name, len(ks), 'frames', ks[0], ks[-1])
json.dump(out, open(f'{R}/analysis/tracks.json', 'w'))
while len(sheet) % 4: sheet.append(np.zeros_like(sheet[0]))
cv2.imwrite(f'{R}/analysis/track_check.jpg', np.vstack([np.hstack(sheet[i:i + 4]) for i in range(0, len(sheet), 4)]))
