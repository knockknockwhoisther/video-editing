"""UNFILMED step 2: dense point cloud from the SfM poses, by triangulating dense optical flow.
For keyframes k, DIS flow k -> k+D (forward-backward checked) gives a correspondence for every pixel; with the
solved poses each pixel pair is triangulated (midpoint of closest approach). Kept only with enough parallax.
Low-parallax far pixels (the distant skyline) cannot be triangulated: they are placed on a 'stage flat' at the
median far depth. That is literally what the data supports: a facade with no back.
Outputs build/cloud.npz: xyz, rgb, attention (number of solved frames whose frustum contains the point), kind."""
import pycolmap, numpy as np, cv2, glob, os
B = '/home/user/video-editing/should_not_exist/unfilmed/build'
rec = pycolmap.Reconstruction(sorted(glob.glob(f'{B}/sparse/*'))[0])
cam = list(rec.cameras.values())[0]; K = cam.calibration_matrix(); W0, H0 = cam.width, cam.height
imgs = {int(im.name[1:6]): im for im in rec.images.values()}
fr = sorted(imgs); print('registered', len(fr), fr[0], fr[-1], cam)
def pose(f):
    T = imgs[f].cam_from_world() if callable(imgs[f].cam_from_world) else imgs[f].cam_from_world
    M = T.matrix(); return M[:, :3], M[:, 3]          # x_cam = R X + t
S = 2   # work at 960x540
Ks = K.copy(); Ks[:2] /= S; w, h = W0 // S, H0 // S
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def load(f): return cv2.resize(cv2.imread(f'{B}/images/f{f:05d}.jpg'), (w, h), interpolation=cv2.INTER_AREA)
ys, xs = np.mgrid[0:h:2, 0:w:2]; P = np.stack([xs.ravel(), ys.ravel()], 1).astype(np.float32)
Kinv = np.linalg.inv(Ks)
XYZ, RGB, KIND = [], [], []
D = 8
for k in fr[::3]:
    if k + D not in imgs: continue
    a, b = load(k), load(k + D)
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    f1 = dis.calc(ga, gb, None); f2 = dis.calc(gb, ga, None)
    xi, yi = P[:, 0].astype(int), P[:, 1].astype(int)
    q = P + f1[yi, xi]
    qi = np.clip(np.round(q).astype(int), [0, 0], [w - 1, h - 1])
    back = q + f2[qi[:, 1], qi[:, 0]]; fb = np.linalg.norm(back - P, axis=1)
    Ra, ta = pose(k); Rb, tb = pose(k + D)
    ca, cb = -Ra.T @ ta, -Rb.T @ tb
    da = (Ra.T @ (Kinv @ np.c_[P, np.ones(len(P))].T)).T; da /= np.linalg.norm(da, axis=1, keepdims=True)
    db = (Rb.T @ (Kinv @ np.c_[q, np.ones(len(q))].T)).T; db /= np.linalg.norm(db, axis=1, keepdims=True)
    # closest approach of two rays
    w0 = ca - cb; A_ = (da * da).sum(1); B_ = (da * db).sum(1); C_ = (db * db).sum(1); D_ = (da * w0).sum(1); E_ = (db * w0).sum(1)
    den = A_ * C_ - B_ ** 2 + 1e-12; s = (B_ * E_ - C_ * D_) / den; t = (A_ * E_ - B_ * D_) / den
    X = (ca + da * s[:, None] + cb + db * t[:, None]) / 2
    ang = np.degrees(np.arccos(np.clip(B_, -1, 1)))
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); sat, val = hsv[yi, xi, 1], hsv[yi, xi, 2]
    gx = np.abs(cv2.Sobel(ga, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(ga, cv2.CV_32F, 0, 1))
    sky = (yi < h * 0.55) & (gx[yi, xi] < 12) & (val > 120)
    good = (fb < 0.6) & (s > 0) & (t > 0) & (ang > 0.35) & ~sky
    col = a[yi, xi][:, ::-1]
    XYZ.append(X[good]); RGB.append(col[good]); KIND.append(np.zeros(good.sum(), np.uint8))
    # stage flat for far, low-parallax, textured, non-sky pixels above the waterline region
    far = (fb < 0.8) & (ang <= 0.35) & ~sky & (s > 0)
    if far.any() and good.sum() > 100:
        dep = np.percentile(((X[good] - ca) @ (Ra[2])), 97)
        Xf = ca + da[far] * dep / np.maximum((da[far] @ Ra[2]), 1e-3)[:, None]
        XYZ.append(Xf); RGB.append(col[far]); KIND.append(np.ones(far.sum(), np.uint8))
    print(k, 'tri', good.sum(), 'flat', far.sum())
xyz = np.concatenate(XYZ).astype(np.float32); rgb = np.concatenate(RGB).astype(np.uint8); kind = np.concatenate(KIND)
# voxel downsample
span = np.percentile(xyz, 99, 0) - np.percentile(xyz, 1, 0); vox = span.max() / 1400
key = np.floor(xyz / vox).astype(np.int64); _, idx = np.unique(key, axis=0, return_index=True)
xyz, rgb, kind = xyz[idx], rgb[idx], kind[idx]
# attention: in how many solved frames does each point fall inside the frustum (in front, inside image)
att = np.zeros(len(xyz), np.int32)
for f in fr:
    R_, t_ = pose(f); pc = xyz @ R_.T + t_; z = pc[:, 2]
    uv = (pc @ K.T); u, v = uv[:, 0] / np.maximum(z, 1e-6), uv[:, 1] / np.maximum(z, 1e-6)
    att += ((z > 0) & (u >= 0) & (u < W0) & (v >= 0) & (v < H0)).astype(np.int32)
cams = {f: [*pose(f)] for f in fr}
np.savez_compressed(f'{B}/cloud.npz', xyz=xyz, rgb=rgb, kind=kind, att=att, K=K, W=W0, H=H0,
                    frames=np.array(fr), R=np.array([cams[f][0] for f in fr]), t=np.array([cams[f][1] for f in fr]))
print('points', len(xyz), 'flat', int(kind.sum()), 'att min/med/max', att.min(), np.median(att), att.max())
