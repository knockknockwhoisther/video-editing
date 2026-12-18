"""P2 chronophotographic statues: past instances of the subject are left exactly where they were in the world
(registered into the present frame), as stills; the live subject keeps moving through her own past."""
import numpy as np, cv2, sys
sys.path.insert(0, '/home/user/video-editing/now2/scripts'); import core as C
import tele
def frame(name, t, every=5, n=10, spray=True):
    img = C.tsample(name, t)
    ks = [t - every * j for j in range(n, 0, -1) if t - every * j >= 0]
    for k in ks:
        M = np.linalg.inv(tele.H_between(name, k, t)).astype(np.float32)        # frame k -> frame t
        src = C.tsample(name, k); m = C.matte(name, k)
        if spray: m = np.maximum(m, 0)
        w = cv2.warpPerspective(src, M, (1920, 1080)); a = cv2.warpPerspective(cv2.GaussianBlur(m, (0, 0), 1.2), M, (1920, 1080))[..., None]
        img = img * (1 - a) + w * a
    m = C.matte(name, t)[..., None]; img = img * (1 - m) + C.tsample(name, t) * m
    return img
