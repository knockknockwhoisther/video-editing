"""Skyline compositing data for S18b: (1) similarity transform of the far skyline band per frame (KLT on
y 330-560, RANSAC partial affine, chained to ref 1240), (2) per-frame sky matte: saturated cyan/blue pixels
connected to the top of each column (column flood from the top stops at the first building pixel)."""
import cv2, numpy as np, json, os
R = '/home/user/video-editing/fpv_stress_test'; REF = 1240; A, B = 1176, 1279
os.makedirs(f'{R}/cache/skymatte', exist_ok=True)
g = {f: cv2.cvtColor(cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'), cv2.COLOR_BGR2GRAY) for f in range(A, B + 1)}
band = np.zeros((1080, 1920), np.uint8); band[330:560, :] = 255
def pair(f0, f1):
    p0 = cv2.goodFeaturesToTrack(g[f0], 800, 0.004, 6, mask=band)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(g[f0], g[f1], p0, None, winSize=(21, 21), maxLevel=3)
    ok = st[:, 0] == 1
    M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=1.0)
    return np.vstack([M, [0, 0, 1]])
T = {REF: np.eye(3)}
for f in range(REF + 1, B + 1): T[f] = pair(f - 1, f) @ T[f - 1]
for f in range(REF - 1, A - 1, -1): T[f] = pair(f + 1, f) @ T[f + 1]
json.dump({str(k): v.tolist() for k, v in T.items()}, open(f'{R}/analysis/skyline_T.json', 'w'))
sheet = []
for f in range(A, B + 1):
    im = cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'); gr = cv2.GaussianBlur(g[f].astype(np.float32), (0, 0), 1.0)
    gm = np.abs(cv2.Sobel(gr, cv2.CV_32F, 0, 1, ksize=3)) + np.abs(cv2.Sobel(gr, cv2.CV_32F, 1, 0, ksize=3))
    det = (gm > 9).astype(np.uint8); det[:250] = 0
    det = cv2.morphologyEx(det, cv2.MORPH_OPEN, np.ones((2, 1), np.uint8))
    first = np.where(det.any(0), det.argmax(0), 1080).astype(np.float32)
    first = cv2.medianBlur(first[None].astype(np.float32), 5)[0] if False else first
    from scipy.ndimage import median_filter, minimum_filter1d
    first = median_filter(first, 5)
    m = (np.arange(1080)[:, None] < first[None, :] - 1).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)
    cv2.imwrite(f'{R}/cache/skymatte/m{f:05d}.png', (m * 255).astype(np.uint8))
    if f in (1180, 1210, 1240, 1270):
        vis = im.copy(); vis[m < 0.5] = (vis[m < 0.5] * 0.3).astype(np.uint8); sheet.append(cv2.resize(vis, (960, 540)))
cv2.imwrite(f'{R}/analysis/skymatte_check.jpg', np.vstack([np.hstack(sheet[:2]), np.hstack(sheet[2:])]))
print('ok')
