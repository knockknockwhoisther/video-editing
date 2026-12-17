"""Phase 3 closure QC: minterpolate block tearing detector for every interpolated hero source frame used by the film.
Tearing = 16 px grid-aligned luminance steps that neither bracketing original has.  Per 64 px tile:
  B(img) = mean |step| on 16-px grid lines / mean |step| off the grid (both directions).
score = max over tiles of B(I) - max(B(A), B(B)) for that tile, restricted to tiles with texture.
Also tries grid phases 0..15 so an offset grid is found (the decode grid may not start at 0)."""
import csv, numpy as np, cv2, json, sys
C = "/tmp/claude-0/s/636408174167/scratchpad/sb_cache/"
W = {"488.0-490.6": ("src_4ffbd6fbb7d8.npy", "src_0cfec6dd823c.npy"), "488.0-491.75": ("src_3aa0fb5378c8.npy", "src_9825e76f17a9.npy")}
T = 64
def gridratio(g, ph):
    dx = np.abs(np.diff(g, axis=1)); dy = np.abs(np.diff(g, axis=0))
    h, w = g.shape
    mx = np.zeros_like(dx, bool); mx[:, (ph + 15) % 16::16] = True
    my = np.zeros_like(dy, bool); my[(ph + 15) % 16::16, :] = True
    def tiles(a, m):
        a = a[:h // T * T - T, :w // T * T - T]; m = m[:a.shape[0], :a.shape[1]]
        s_on = (a * m).reshape(a.shape[0] // T, T, a.shape[1] // T, T).sum((1, 3)); n_on = m.reshape(a.shape[0] // T, T, a.shape[1] // T, T).sum((1, 3))
        s_all = a.reshape(a.shape[0] // T, T, a.shape[1] // T, T).sum((1, 3))
        return s_on / np.maximum(n_on, 1), (s_all - s_on) / np.maximum(T * T - n_on, 1)
    on_x, off_x = tiles(dx, mx); on_y, off_y = tiles(dy, my)
    on, off = (on_x + on_y) / 2, (off_x + off_y) / 2
    return on / (off + 0.5), off
G = lambda im: cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY).astype(np.float32)
rows = list(csv.DictReader(open("qc/interp_audit.csv")))
u = {}
for r in rows: u[(r["window"], int(r["i96"]))] = r
arr = {k: tuple(np.load(C + n, mmap_mode="r") for n in v) for k, v in W.items()}
# find the grid phase on the three known bad frames
def score(win, i, ph):
    a96, a24 = arr[win]; j = i // 4
    gI, gA, gB = G(a96[i]), G(a24[j]), G(a24[min(j + 1, len(a24) - 1)])
    rI, off = gridratio(gI, ph); rA, _ = gridratio(gA, ph); rB, _ = gridratio(gB, ph)
    d = (rI - np.maximum(rA, rB)) * (off > 0.6)
    iy, ix = np.unravel_index(np.argmax(d), d.shape)
    return float(d.max()), float(np.sort(d.ravel())[-3]), (int(ix * T + T // 2), int(iy * T + T // 2))
ph_scores = {ph: sum(score("488.0-491.75", i, ph)[0] for i in (394, 398, 402)) for ph in range(16)}
PH = max(ph_scores, key=ph_scores.get); print("grid phase", PH, {k: round(v, 2) for k, v in ph_scores.items()})
out = []
for (win, i), r in sorted(u.items()):
    s1, s3, loc = score(win, i, PH)
    out.append(dict(window=win, i96=i, kind=r["kind"], phase=r["phase"], tear_max=round(s1, 3), tear_3rd=round(s3, 3), loc=loc,
                    film_frames=sorted({int(x["f"]) for x in rows if x["window"] == win and int(x["i96"]) == i})))
json.dump(out, open("qc/blockiness.json", "w"), indent=0)
orig = sorted(o["tear_max"] for o in out if o["kind"] == "original")
print("originals tear_max: median %.3f p95 %.3f max %.3f" % (np.median(orig), np.percentile(orig, 95), orig[-1]))
for o in sorted(out, key=lambda o: -o["tear_max"])[:30]:
    print(o["window"], o["i96"], o["kind"], o["phase"], o["tear_max"], o["tear_3rd"], o["loc"], o["film_frames"])
