"""Phase 3 closure QC: audit every interpolated hero source frame actually used by the film (frames 486-656).
For each read: 96 fps index, whether it is an original 24 fps frame, and for interpolated frames
  - resid: block residual (16 px blocks, p99 and max, 0-255) against an independent Farneback flow interpolation from
    the bracketing originals A, B at the same phase (calibration: the same metric predicting an ORIGINAL frame from
    its neighbours two frames apart, 'calib');
  - detail: Laplacian variance relative to the mean of A and B (inconsistent sharpness)."""
import json, glob, numpy as np, cv2, csv
C = "/tmp/claude-0/s/636408174167/scratchpad/sb_cache/"
W = {(488.0, 490.6): ("src_4ffbd6fbb7d8.npy", "src_0cfec6dd823c.npy"), (488.0, 491.75): ("src_3aa0fb5378c8.npy", "src_9825e76f17a9.npy")}
PAD0 = 487.5
R = sorted((json.loads(l) for p in glob.glob("qc/smooth_trace_*.jsonl") for l in open(p)), key=lambda r: r["f"])
reads = [(r["f"], (x[0], x[1]), x[2]) for r in R for x in r["reads"] if x[3]]
G = lambda im: cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY)
def flowinterp(A, B, p):
    a, b = G(A), G(B)
    fab = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 5, 21, 5, 7, 1.5, 0)
    fba = cv2.calcOpticalFlowFarneback(b, a, None, 0.5, 5, 21, 5, 7, 1.5, 0)
    h, w = a.shape; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    # backward warp approximations: I(x) ~ A(x - p*fab) ~ B(x - (1-p)*fba)
    wa = cv2.remap(np.asarray(A), gx - p * fab[..., 0], gy - p * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    wb = cv2.remap(np.asarray(B), gx - (1 - p) * fba[..., 0], gy - (1 - p) * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return wa.astype(np.float32), wb.astype(np.float32)
def blockres(I, wa, wb):
    I = np.asarray(I).astype(np.float32)
    e = np.minimum(np.abs(I - wa).mean(2), np.abs(I - wb).mean(2))        # either side may explain it (occlusions)
    h, w = e.shape; e = e[:h // 16 * 16, :w // 16 * 16].reshape(h // 16, 16, w // 16, 16).mean((1, 3))
    iy, ix = np.unravel_index(np.argmax(e), e.shape)
    return float(np.percentile(e, 99)), float(e.max()), (int(ix * 16 + 8), int(iy * 16 + 8))
lap = lambda im: float(cv2.Laplacian(G(im), cv2.CV_32F).var())
cache, rows = {}, []
for f, win, st in reads:
    a96, a24 = (np.load(C + n, mmap_mode="r") for n in W[win])
    x = (st - PAD0)
    i = min(max(int(round(x * 96)), 0), len(a96) - 1)
    j0 = int(np.floor(i / 4)); ph = i / 4 - j0
    key = (win, i)
    if key not in cache:
        I = a96[i]
        orig = float(np.abs(I.astype(np.int16) - a24[min(j0, len(a24) - 1)]).mean()) if ph == 0 else None
        if ph == 0:
            A, B = a24[j0 - 1], a24[j0 + 1]; wa, wb = flowinterp(A, B, 0.5)
            p99, mx, loc = blockres(I, wa, wb); kind = "original"
            d = lap(I) / ((lap(A) + lap(B)) / 2)
        else:
            A, B = a24[j0], a24[j0 + 1]; wa, wb = flowinterp(A, B, ph)
            p99, mx, loc = blockres(I, wa, wb); kind = "interp"
            d = lap(I) / ((lap(A) + lap(B)) / 2)
        cache[key] = dict(i96=i, phase=ph, kind=kind, orig_match=orig, p99=round(p99, 2), max=round(mx, 2), loc=loc, detail_ratio=round(d, 3))
    rows.append(dict(f=f, t=round(f / 30, 3), window=f"{win[0]}-{win[1]}", st=st, **cache[key]))
with open("qc/interp_audit.csv", "w", newline="") as fh:
    wr = csv.DictWriter(fh, rows[0].keys()); wr.writeheader(); wr.writerows(rows)
u = list(cache.values())
cal = [v for v in u if v["kind"] == "original"]; it = [v for v in u if v["kind"] == "interp"]
s = dict(reads=len(rows), film_frames=len({r["f"] for r in rows}), unique_source_frames=len(u), originals=len(cal), interpolated=len(it),
         orig_match_max=max(v["orig_match"] for v in cal) if cal else None,
         calib_p99_median=float(np.median([v["p99"] for v in cal])), calib_max_p95=float(np.percentile([v["max"] for v in cal], 95)),
         interp_p99_median=float(np.median([v["p99"] for v in it])), interp_max_p95=float(np.percentile([v["max"] for v in it], 95)),
         detail_ratio_interp_min=min(v["detail_ratio"] for v in it), detail_ratio_interp_median=float(np.median([v["detail_ratio"] for v in it])))
json.dump(s, open("qc/interp_audit_summary.json", "w"), indent=1); print(json.dumps(s, indent=1))
