"""QC: ghosting / double contours in every interpolated hero source frame used.  Per 32 px block where A and B differ
(real motion, |A-B| > 12): ghost if I is much closer to the cross-fade p-blend of A and B than to either motion-compensated
estimate (Farneback warps), i.e. err_blend < 0.6 * err_warp.  Reports the ghost-block share per frame."""
import csv, json, numpy as np, cv2
C = "/tmp/claude-0/s/636408174167/scratchpad/sb_cache/"
W = {"488.0-490.6": ("src_4ffbd6fbb7d8.npy", "src_0cfec6dd823c.npy"), "488.0-491.75": ("src_3aa0fb5378c8.npy", "src_9825e76f17a9.npy")}
arr = {k: tuple(np.load(C + n, mmap_mode="r") for n in v) for k, v in W.items()}
G = lambda im: cv2.resize(cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY), (960, 402), interpolation=cv2.INTER_AREA).astype(np.float32)
def bm(e): h, w = e.shape; e = e[:h // 16 * 16, :w // 16 * 16]; return e.reshape(h // 16, 16, w // 16, 16).mean((1, 3))
gx, gy = np.meshgrid(np.arange(960, dtype=np.float32), np.arange(402, dtype=np.float32))
rows = list(csv.DictReader(open("qc/interp_audit.csv"))); seen = {}; out = []
for r in rows:
    key = (r["window"], int(r["i96"]))
    if key in seen or r["kind"] != "interp": continue
    a96, a24 = arr[r["window"]]; i = key[1]; j = i // 4; p = i / 4 - j
    I, A, B = G(a96[i]), G(a24[j]), G(a24[j + 1])
    f = cv2.calcOpticalFlowFarneback(A.astype(np.uint8), B.astype(np.uint8), None, 0.5, 4, 21, 4, 7, 1.5, 0)
    wa = cv2.remap(A, gx - p * f[..., 0], gy - p * f[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    eb, ew, mot = bm(np.abs(I - ((1 - p) * A + p * B))), bm(np.abs(I - wa)), bm(np.abs(A - B))
    g = (mot > 12) & (eb < 0.6 * ew)
    seen[key] = 1
    out.append(dict(window=r["window"], i96=i, phase=p, moving_blocks=int((mot > 12).sum()), ghost_blocks=int(g.sum()), ghost_share=round(float(g.sum() / max((mot > 12).sum(), 1)), 4)))
json.dump(out, open("qc/ghost.json", "w"), indent=0)
sh = np.array([o["ghost_share"] for o in out])
print("frames", len(out), "ghost share median", np.median(sh), "p95", np.percentile(sh, 95), "max", sh.max())
for o in sorted(out, key=lambda o: -o["ghost_share"])[:8]: print(o)
