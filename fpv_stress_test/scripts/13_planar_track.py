"""Planar track of the bay/causeway plane in S18b (f1150-1279): KLT features in the lower 70% of frame
(water edges, causeway, bridge, ships), RANSAC homography between consecutive frames, chained to reference
frame 1200. Saves analysis/plane_H.json (3x3, 1920x1080 space, maps ref -> frame k)."""
import cv2, numpy as np, json
R = '/home/user/video-editing/fpv_stress_test'; REF = 1200; A, B = 1150, 1279
g = {f: cv2.cvtColor(cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'), cv2.COLOR_BGR2GRAY) for f in range(A, B + 1)}
mask = np.zeros((1080, 1920), np.uint8); mask[330:, :] = 255
def pairH(f0, f1):
    p0 = cv2.goodFeaturesToTrack(g[f0], 1500, 0.005, 8, mask=mask)
    p1, st, _ = cv2.calcOpticalFlowPyrLK(g[f0], g[f1], p0, None, winSize=(31, 31), maxLevel=4)
    pb, st2, _ = cv2.calcOpticalFlowPyrLK(g[f1], g[f0], p1, None, winSize=(31, 31), maxLevel=4)
    ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm(pb - p0, axis=2)[:, 0] < 0.7)
    H, inl = cv2.findHomography(p0[ok], p1[ok], cv2.RANSAC, 1.5)
    return H, int(inl.sum()), int(ok.sum())
Hs = {REF: np.eye(3)}; stats = {}
for f in range(REF + 1, B + 1):
    H, ni, nt = pairH(f - 1, f); Hs[f] = H @ Hs[f - 1]; stats[f] = (ni, nt)
for f in range(REF - 1, A - 1, -1):
    H, ni, nt = pairH(f + 1, f); Hs[f] = H @ Hs[f + 1]; stats[f] = (ni, nt)
json.dump({str(k): np.asarray(v).tolist() for k, v in Hs.items()}, open(f'{R}/analysis/plane_H.json', 'w'))
print('min inliers', min(s[0] for s in stats.values()), 'median', np.median([s[0] for s in stats.values()]))
# check: draw a reference grid on the water, re-projected into a few frames
quad = np.float32([[1180, 760], [1700, 760], [1900, 1060], [1150, 1060]])
sheet = []
for f in (1150, 1175, 1200, 1230, 1260, 1279):
    im = cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg')
    q = cv2.perspectiveTransform(quad[None], np.asarray(Hs[f]))[0]
    cv2.polylines(im, [q.astype(np.int32)], True, (0, 0, 255), 3); cv2.putText(im, f'f{f}', (40, 80), 0, 2, (0, 255, 255), 4)
    sheet.append(cv2.resize(im, (640, 360)))
cv2.imwrite(f'{R}/analysis/plane_check.jpg', np.vstack([np.hstack(sheet[:3]), np.hstack(sheet[3:])]))
