"""UNFILMED step 3: (1) density filter removing isolated floaters, (2) occlusion-aware attention:
for every solved frame, z-buffer the cloud from that camera (480x270) and count the points that are the
visible surface (depth within 3% of the z-buffer). attention = number of frames that actually saw the point."""
import numpy as np, cv2
B = '/home/user/video-editing/should_not_exist/unfilmed/build'
C = dict(np.load(f'{B}/cloud.npz')); xyz = C['xyz']
span = np.percentile(xyz, 99, 0) - np.percentile(xyz, 1, 0); vox = span.max() / 300
key = np.floor(xyz / vox).astype(np.int64); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
keep = cnt[inv.ravel()] >= 4
print('density filter keeps', keep.sum(), 'of', len(keep))
for k in ('xyz', 'rgb', 'kind'): C[k] = C[k][keep]
xyz = C['xyz']; K = C['K'].copy(); K[:2] /= 4; w, h = 480, 270
att = np.zeros(len(xyz), np.int32)
for R, t in zip(C['R'], C['t']):
    pc = xyz @ R.T + t; z = pc[:, 2]; ok = z > 1e-3
    uv = pc @ K.T; u = np.round(uv[:, 0] / np.maximum(uv[:, 2], 1e-6)).astype(int); v = np.round(uv[:, 1] / np.maximum(uv[:, 2], 1e-6)).astype(int)
    ok &= (u >= 0) & (u < w) & (v >= 0) & (v < h)
    idx = np.where(ok, v * w + u, 0); zb = np.full(w * h, np.inf)
    np.minimum.at(zb, idx[ok], z[ok])
    vis = ok & (z <= zb[idx] * 1.03)
    att += vis
C['att'] = att
np.savez_compressed(f'{B}/cloud.npz', **C)
print('attention pct 5/25/50/75/95:', np.percentile(att, [5, 25, 50, 75, 95]), 'max', att.max())
