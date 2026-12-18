"""Silhouette profile per source frame: for each column, the first row (from the top) where the image leaves the
sky: strong gradient on a darker-than-sky pixel, after smoothing; clouds are suppressed by requiring the next 12
rows to stay non-sky. Output: build/profiles.npz {frame: 1920 heights in 0..1 (1 = reaches the top)}."""
import numpy as np, cv2, sys
from scipy.ndimage import median_filter, uniform_filter1d
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
RANGES = [(466, 523), (1116, 1146), (430, 464), (1176, 1279)]
out = {}
for a, b in RANGES:
    for f in range(a, b + 1):
        im = sx.src(f)
        if f >= 1176:   # the aerial: reuse the validated edge-based sky matte from the ZINDAGI project
            m = cv2.imread(f'/home/user/video-editing/fpv_stress_test/cache/skymatte/m{f:05d}.png', cv2.IMREAD_GRAYSCALE) > 127
            first = np.where((~m).any(0), (~m).argmax(0), 1079).astype(np.float32)
        else:
            g = cv2.GaussianBlur(im.mean(2), (0, 0), 1.2)
            gm = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
            hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); cloud = (hsv[..., 2] > 0.72) & (hsv[..., 1] < 0.28)
            cand = ((gm > 0.10) & ~cloud).astype(np.float32) + ((hsv[..., 2] < 0.42)).astype(np.float32)
            dens = cv2.blur(np.clip(cand, 0, 1), (9, 21)) > 0.35
            dens[:30] = False
            first = np.where(dens.any(0), dens.argmax(0), 1079).astype(np.float32)
        first = median_filter(first, 9); out[f] = 1 - first / 1080
np.savez_compressed('/home/user/video-editing/should_not_exist/variable_area/build/profiles.npz', **{str(k): v for k, v in out.items()})
sheet = []
for f in (480, 1125, 445, 1260):
    im = (sx.src(f) * 255).astype(np.uint8).copy(); p = out[f]
    pts = np.stack([np.arange(1920), (1 - p) * 1080], 1).astype(np.int32); cv2.polylines(im, [pts], False, (255, 120, 0), 4)
    sheet.append(cv2.resize(im, (960, 540)))
cv2.imwrite('/tmp/claude-0/s/585039665907/scratchpad/va_prof.jpg', np.vstack([np.hstack(sheet[:2]), np.hstack(sheet[2:])])[:, :, ::-1]); print(len(out))
