"""QC sheets: 1:1 crops (256 px) of interpolated source frames at their worst tearing tile, next to original A.
python3 qc_tear_sheet.py OUT START COUNT   (ranked by tear_max)"""
import json, sys, numpy as np, cv2
C = "/tmp/claude-0/s/636408174167/scratchpad/sb_cache/"
W = {"488.0-490.6": ("src_4ffbd6fbb7d8.npy", "src_0cfec6dd823c.npy"), "488.0-491.75": ("src_3aa0fb5378c8.npy", "src_9825e76f17a9.npy")}
arr = {k: tuple(np.load(C + n, mmap_mode="r") for n in v) for k, v in W.items()}
out, s, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
O = sorted((o for o in json.load(open("qc/blockiness.json")) if o["kind"] == "interp"), key=lambda o: -o["tear_max"])[s:s + n]
S = 224; tiles = []
for k, o in enumerate(O):
    a96, a24 = arr[o["window"]]; x, y = o["loc"]; x0 = max(0, min(1920 - S, x - S // 2)); y0 = max(0, min(804 - S, y - S // 2))
    pair = []
    for lab, im in ((f"#{s+k+1} {o['window'][-6:]} i{o['i96']} f{o['film_frames']} {o['tear_max']}", a96[o["i96"]]), ("orig A", a24[o["i96"] // 4])):
        c = cv2.cvtColor(np.ascontiguousarray(im[y0:y0 + S, x0:x0 + S]), cv2.COLOR_RGB2BGR).copy()
        cv2.putText(c, lab, (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.36, (60, 6, 225), 1); pair.append(c)
    tiles.append(np.hstack(pair + [np.full((S, 6, 3), 235, np.uint8)]))
cols = 3; rows = [np.hstack(tiles[i:i + cols] + [np.full_like(tiles[0], 235)] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 92])
