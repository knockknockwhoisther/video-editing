"""QC: map each flagged interpolated source tile into the film frame that shows it (SIFT + RANSAC similarity) and cut
1:1 film crops, P3 final vs v1 stepped.  python3 qc_film_crops.py OUT N  (top N visible frames by tear score)"""
import json, sys, numpy as np, cv2
C = "/tmp/claude-0/s/636408174167/scratchpad/sb_cache/"
W = {"488.0-490.6": "src_4ffbd6fbb7d8.npy", "488.0-491.75": "src_3aa0fb5378c8.npy"}
arr = {k: np.load(C + v, mmap_mode="r") for k, v in W.items()}
vis = json.load(open("qc/film_vs_stepped_diff.json"))
O = [o for o in json.load(open("qc/blockiness.json")) if o["kind"] == "interp"]
cand = []
for o in O:
    for f in o["film_frames"]:
        if vis[str(f)][0] > 8: cand.append((o["tear_max"], f, o))
cand.sort(key=lambda c: -c[0]); N = int(sys.argv[2]); seen = set(); tiles = []; maplog = []
sift = cv2.SIFT_create(4000); S = 260
for sc, f, o in cand:
    if f in seen: continue
    seen.add(f)
    src = cv2.cvtColor(np.asarray(arr[o["window"]][o["i96"]]), cv2.COLOR_RGB2GRAY)
    fin = cv2.imread(f"frames/film_p3/{f:05d}.png"); stp = cv2.imread(f"frames/film_p3_stepped/{f:05d}.png")
    g = cv2.cvtColor(fin, cv2.COLOR_BGR2GRAY)
    k1, d1 = sift.detectAndCompute(src, None); k2, d2 = sift.detectAndCompute(g, None)
    m = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance] if d2 is not None else []
    if len(m) < 8:
        maplog.append(dict(f=f, mapped=False)); x, y = 540, 1400
    else:
        M, inl = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in m]), np.float32([k2[a.trainIdx].pt for a in m]), method=cv2.RANSAC, ransacReprojThreshold=4)
        x, y = (M @ np.array([*o["loc"], 1.0])).astype(int); s = float(np.hypot(M[0, 0], M[0, 1]))
        maplog.append(dict(f=f, mapped=True, scale=round(s, 2), inliers=int(inl.sum()), loc=[int(x), int(y)]))
    x0 = int(np.clip(x - S // 2, 0, 1080 - S)); y0 = int(np.clip(y - S // 2, 0, 1920 - S))
    pair = []
    for lab, im in ((f"f{f} final {sc}", fin), ("v1 stepped", stp)):
        c = im[y0:y0 + S, x0:x0 + S].copy(); cv2.putText(c, lab, (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (60, 6, 225), 1); pair.append(c)
    tiles.append(np.hstack(pair + [np.full((S, 6, 3), 235, np.uint8)]))
    if len(tiles) == N: break
cols = 3; rows = [np.hstack(tiles[i:i + cols] + [np.full_like(tiles[0], 235)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump(maplog, open(sys.argv[1] + ".map.json", "w"))
print(maplog)
