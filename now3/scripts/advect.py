"""P3 motion transfer: the causeway is carried by the skier's motion field. Each frame the accumulated image is warped
by the skier's optical flow (her spray, her stride), while the causeway's own present seeps back in where her motion is
still. Her movement reorganises a world she never visited."""
import numpy as np, cv2, sys
sys.path.insert(0, '/home/user/video-editing/now2/scripts'); import core as C
def run(t0, n, gain=1.0, heal=0.04, out_at=()):
    img = C.tsample('causeway', t0); res = {}
    F = C.FL('rider')
    for i in range(n):
        f = cv2.resize(F[min(10 + i, len(F) - 1)].astype(np.float32), (1920, 1080)) * gain
        mx = (C.XX - f[..., 0]).astype(np.float32); my = (C.YY - f[..., 1]).astype(np.float32)
        img = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        mag = np.linalg.norm(f, axis=2)[..., None]; still = np.exp(-mag / 6)
        img = img * (1 - heal * still) + C.tsample('causeway', t0 + i * 0.6) * heal * still
        if i in out_at: res[i] = img.copy()
    return res
