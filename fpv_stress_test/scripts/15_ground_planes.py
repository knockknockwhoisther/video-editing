"""Ground-plane homography chains for world-anchored notation trails.
For each range: KLT features inside a ground mask, forward/backward-checked, RANSAC homography between
consecutive frames, chained to a reference frame. Output analysis/ground_H.json {name: {frame: H(ref->k)}}.
Moving subjects (the car) are a small fraction of features and are rejected by RANSAC."""
import cv2, numpy as np, json
R = '/home/user/video-editing/fpv_stress_test'
JOBS = {'S04': (176, 202, 184, 520), 'S15': (912, 945, 930, 380), 'S17': (1024, 1100, 1060, 0)}
out = {}
for name, (a, b, ref, ytop) in JOBS.items():
    g = {f: cv2.cvtColor(cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'), cv2.COLOR_BGR2GRAY) for f in range(a, b + 1)}
    m = np.zeros((1080, 1920), np.uint8); m[ytop:, :] = 255
    def pair(f0, f1):
        p0 = cv2.goodFeaturesToTrack(g[f0], 1500, 0.004, 8, mask=m)
        p1, st, _ = cv2.calcOpticalFlowPyrLK(g[f0], g[f1], p0, None, winSize=(31, 31), maxLevel=4)
        pb, st2, _ = cv2.calcOpticalFlowPyrLK(g[f1], g[f0], p1, None, winSize=(31, 31), maxLevel=4)
        ok = (st[:, 0] == 1) & (st2[:, 0] == 1) & (np.linalg.norm(pb - p0, axis=2)[:, 0] < 1.0)
        H, inl = cv2.findHomography(p0[ok], p1[ok], cv2.RANSAC, 2.0); return H, int(inl.sum())
    Hs = {ref: np.eye(3)}; mins = 1e9
    for f in range(ref + 1, b + 1): H, n = pair(f - 1, f); Hs[f] = H @ Hs[f - 1]; mins = min(mins, n)
    for f in range(ref - 1, a - 1, -1): H, n = pair(f + 1, f); Hs[f] = H @ Hs[f + 1]; mins = min(mins, n)
    out[name] = {str(k): v.tolist() for k, v in Hs.items()}; print(name, 'min inliers', mins)
json.dump(out, open(f'{R}/analysis/ground_H.json', 'w'))
# check: tracked subject positions projected into the reference plane, re-projected into last frame
T = json.load(open(f'{R}/analysis/tracks.json')); sheet = []
for name, tr, rng in (('S04', 'wheel_S04', (176, 198)), ('S15', 'car_S15', (915, 945)), ('S17', 'car_S17', (1030, 1100))):
    H = {int(k): np.array(v) for k, v in out[name].items()}
    pts = []
    for f in range(rng[0], rng[1] + 1):
        p = np.array(T[tr][str(f)]) + (np.array([0, 75]) if name == 'S04' else 0)
        pts.append(cv2.perspectiveTransform(np.float32([[p]]), np.linalg.inv(H[f]))[0, 0])
    for show in (rng[0] + (rng[1] - rng[0]) // 2, rng[1]):
        im = cv2.imread(f'{R}/cache/src1k/f{show:05d}.jpg')
        q = cv2.perspectiveTransform(np.float32([pts]), H[show])[0]
        cv2.polylines(im, [q.astype(np.int32)], False, (40, 60, 230), 5); cv2.putText(im, f'{name} f{show}', (30, 70), 0, 2, (0, 255, 255), 4)
        sheet.append(cv2.resize(im, (640, 360)))
cv2.imwrite(f'{R}/analysis/ground_trail_check.jpg', np.vstack([np.hstack(sheet[i:i + 2]) for i in range(0, 6, 2)]))
