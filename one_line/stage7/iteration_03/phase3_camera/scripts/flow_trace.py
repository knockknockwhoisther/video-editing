"""3A: screen-space motion of a rendered film, from its frames (what the viewer actually sees move).
python3 flow_trace.py FRAMEDIR OUT.json  [--every 1]
Per consecutive pair at 1/4 res (270x480): Farneback flow -> median/p90 magnitude (px/frame at 1080 wide),
a least-squares similarity fit (tx, ty, zoom %, rot deg) and its residual (parallax / non-rigid motion),
plus mean abs difference (cut / flash detector) and 'held' (near-identical frames)."""
import os, sys, json, numpy as np, cv2
d, out = sys.argv[1], sys.argv[2]
files = sorted(f for f in os.listdir(d) if f.endswith(".png"))
def load(f):
    im = cv2.imread(os.path.join(d, f), cv2.IMREAD_GRAYSCALE)
    return cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
H, W = 480, 270
yy, xx = np.mgrid[0:H:6, 0:W:6].astype(np.float32)
xc, yc = xx - W / 2, yy - H / 2
res = []
prev = load(files[0])
for i in range(1, len(files)):
    cur = load(files[i])
    fl = cv2.calcOpticalFlowFarneback(prev, cur, None, 0.5, 4, 21, 3, 5, 1.1, 0)
    u, v = fl[::6, ::6, 0], fl[::6, ::6, 1]
    tex = cv2.Laplacian(prev, cv2.CV_32F)[::6, ::6]
    m = np.abs(tex) > 4                       # only where there is texture to track
    mag = np.hypot(u, v)[m] * 4 if m.sum() > 50 else np.array([0.0])
    rec = {"i": i, "t": i / 30, "mad": float(np.abs(cur.astype(np.float32) - prev).mean()),
           "med": float(np.median(mag)), "p90": float(np.percentile(mag, 90)), "tex": int(m.sum())}
    if m.sum() > 50:
        X, Y, U, V = xc[m], yc[m], u[m], v[m]
        # u = a*x - b*y + tx ; v = b*x + a*y + ty  (a = zoom-1, b = rot)
        A = np.zeros((2 * len(X), 4), np.float32)
        A[0::2] = np.stack([X, -Y, np.ones_like(X), np.zeros_like(X)], 1)
        A[1::2] = np.stack([Y, X, np.zeros_like(X), np.ones_like(X)], 1)
        bb = np.empty(2 * len(X), np.float32); bb[0::2] = U; bb[1::2] = V
        p, *_ = np.linalg.lstsq(A, bb, rcond=None)
        r = A @ p - bb
        rec.update(tx=float(p[2] * 4), ty=float(p[3] * 4), zoom=float(p[0] * 100), rot=float(np.degrees(p[1])),
                   resid=float(np.sqrt((r ** 2).mean()) * 4))
    res.append(rec); prev = cur
json.dump(res, open(out, "w"))
print("done", len(res))
