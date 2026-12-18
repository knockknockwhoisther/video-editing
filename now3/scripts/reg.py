"""Frame-to-frame registration of a shot on its FAR region (depth): homography H[i] maps frame i+1 -> frame i
(full-res px). For a forward flight this is the zoom that puts the future inside the present."""
import numpy as np, cv2, sys
sys.path.insert(0, '/home/user/video-editing/now2/scripts'); import core as C
orb = cv2.ORB_create(5000, fastThreshold=8); bf = cv2.BFMatcher(cv2.NORM_HAMMING)
def feats(name, i, far_q=0.5):
    g = cv2.cvtColor(cv2.resize(np.asarray(C.V(name)[i]), (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
    m = None
    try:
        d = C.DEP(name)[min(i, len(C.DEP(name)) - 1)].astype(np.float32); d = cv2.resize(d, (960, 540))
        m = (d < np.quantile(d, far_q)).astype(np.uint8) * 255                      # far half of the scene
        try:
            mt = cv2.resize(C.MAT(name)[i], (960, 540)); m[cv2.dilate(mt, np.ones((41, 41), np.uint8)) > 40] = 0   # never the subject
        except Exception: pass
    except Exception: pass
    return orb.detectAndCompute(g, m)
def chain(name, step=1):
    T = len(C.V(name)); F = [feats(name, i) for i in range(T)]; Hs = []; inl = []
    for i in range(T - 1):
        (ka, da), (kb, db) = F[i], F[i + 1]; ms = bf.knnMatch(da, db, k=2); good = [m for m, n in ms if m.distance < 0.75 * n.distance]
        pa = np.float32([ka[m.queryIdx].pt for m in good]) * 2; pb = np.float32([kb[m.trainIdx].pt for m in good]) * 2
        H, msk = cv2.findHomography(pb, pa, cv2.RANSAC, 2.5, maxIters=4000); Hs.append(H / H[2, 2]); inl.append(int(msk.sum()))
    Hs = np.array(Hs); np.save(f'/home/user/video-editing/now3/build/H_{name}.npy', Hs); return Hs, inl
if __name__ == '__main__':
    for n in sys.argv[1:]:
        Hs, inl = chain(n); print(n, len(Hs), 'inliers min/med', min(inl), int(np.median(inl)), 'zoom/frame', np.round([np.sqrt(abs(np.linalg.det(h[:2, :2]))) for h in Hs[::20]], 4))
