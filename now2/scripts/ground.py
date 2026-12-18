"""Chase ground reconstruction: the overhead chase is (nearly) a plane, so consecutive frames are related by
homographies. Chain them (car excluded, ORB + RANSAC) into frame 0's view; then every frame, and the car in every
frame, has a position on one shared ground. Output: H[k] (frame k full-res px -> ground px, ground = frame 0 x S)."""
import numpy as np, cv2, sys
sys.path.insert(0, '/home/user/video-editing/now/scripts'); import vol
V = vol.load('chase'); T = len(V)
CAR = np.load('/home/user/video-editing/now/analysis/subjects.npz')['car']
orb = cv2.ORB_create(6000, fastThreshold=10)
def feats(i):
    g = cv2.cvtColor(cv2.resize(np.asarray(V[i]), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    m = (cv2.dilate(CAR[i], np.ones((41, 41), np.uint8)) == 0).astype(np.uint8) * 255
    return orb.detectAndCompute(g, m)
bf = cv2.BFMatcher(cv2.NORM_HAMMING)
def pair(a, b):
    ka, da = a; kb, db = b; ms = bf.knnMatch(da, db, k=2); good = [m for m, n in ms if m.distance < 0.75 * n.distance]
    pa = np.float32([ka[m.queryIdx].pt for m in good]) * 2; pb = np.float32([kb[m.trainIdx].pt for m in good]) * 2
    Hm, inl = cv2.findHomography(pb, pa, cv2.RANSAC, 3.0, maxIters=5000); return Hm, int(inl.sum()), len(good)   # b -> a
if __name__ == '__main__':
    F = [feats(i) for i in range(T)]; Hs = [np.eye(3)]; log = []
    for k in range(1, T):
        Hm, ni, ng = pair(F[k - 1], F[k]); Hs.append(Hs[-1] @ Hm); log.append(ni)
    Hs = np.array([h / h[2, 2] for h in Hs]); np.save('/home/user/video-editing/now2/build/chase_H.npy', Hs)
    print('inliers min/median', min(log), int(np.median(log))); print([round(float(np.sqrt(abs(np.linalg.det(h[:2, :2])))), 3) for h in Hs[::8]])
