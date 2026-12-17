"""QC (film level, frames 480-660): temporal consistency and sharpness pulsing, P2 vs P3 v1 (stepped) vs P3 final.
 tc: mean |F(t) - mean(warp(F(t-1)), warp(F(t+1)))| with Farneback flow, half resolution: new wobble/flicker or warping
     raises it; spikes are listed.
 sharp: Laplacian variance (half res) per frame; pulsing = mean |sharp(t) - (sharp(t-1)+sharp(t+1))/2| / mean sharp."""
import cv2, numpy as np, json, csv, glob, collections
B = "/home/user/video-editing/one_line/stage7/iteration_03/"
D = {"P2": B + "phase2_footage/frames/film_p2", "P3v1": B + "phase3_camera/frames/film_p3_stepped", "P3": B + "phase3_camera/frames/film_p3"}
ld = lambda d, f: cv2.resize(cv2.imread(f"{d}/{f:05d}.png", 0), (540, 960), interpolation=cv2.INTER_AREA).astype(np.float32)
def warp(src, ref):
    fl = cv2.calcOpticalFlowFarneback(ref.astype(np.uint8), src.astype(np.uint8), None, 0.5, 4, 21, 4, 7, 1.5, 0)
    h, w = ref.shape; gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    return cv2.remap(src, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
out = {}
for k, d in D.items():
    fr = {f: ld(d, f) for f in range(480, 661)}
    tc, sh = {}, {}
    for f in range(481, 660):
        pred = (warp(fr[f - 1], fr[f]) + warp(fr[f + 1], fr[f])) / 2
        e = np.abs(fr[f] - pred); tc[f] = float(e.mean()); 
        blk = e[:960 // 32 * 32, :540 // 30 * 30]
        tc[f] = (round(float(e.mean()), 3), round(float(np.percentile(e, 99.5)), 1))
    for f in range(480, 661): sh[f] = float(cv2.Laplacian(fr[f], cv2.CV_32F).var())
    out[k] = dict(tc=tc, sharp=sh)
json.dump(out, open(B + "phase3_camera/qc/temporal.json", "w"))
SEG = {"S6 486-548": (486, 548), "S7 549-635 (hero visible)": (549, 635)}
rep = {}
for name, (a, b) in SEG.items():
    for k in D:
        tcm = np.mean([out[k]["tc"][f][0] for f in range(a, b + 1)]); tcp = np.max([out[k]["tc"][f][1] for f in range(a, b + 1)])
        s = out[k]["sharp"]; pul = np.mean([abs(s[f] - (s[f - 1] + s[f + 1]) / 2) for f in range(a, b + 1)]) / np.mean([s[f] for f in range(a, b + 1)])
        rep[f"{name} {k}"] = dict(tc_mean=round(float(tcm), 3), tc_p995_max=round(float(tcp), 1), sharp_mean=round(float(np.mean([s[f] for f in range(a, b + 1)])), 1), sharp_pulsing=round(float(pul), 4))
# sharpness: frames showing an ORIGINAL source frame vs only interpolated ones (P3 final)
rows = list(csv.DictReader(open(B + "phase3_camera/qc/interp_audit.csv")))
kinds = collections.defaultdict(set)
for r in rows: kinds[int(r["f"])].add(r["kind"])
s = out["P3"]["sharp"]; vis = json.load(open(B + "phase3_camera/qc/film_vs_stepped_diff.json"))
o_ = [s[f] for f in kinds if "original" in kinds[f] and vis[str(f)][0] > 8]; i_ = [s[f] for f in kinds if kinds[f] == {"interp"} and vis[str(f)][0] > 8]
rep["P3 sharp, frames with an original source read"] = round(float(np.mean(o_)), 1); rep["P3 sharp, interpolated-only frames"] = round(float(np.mean(i_)), 1)
# spikes: P3 frames where tc exceeds both P2 and v1 at the same frame by >25%
rep["P3_tc_spikes"] = [f for f in range(486, 636) if out["P3"]["tc"][f][0] > 1.25 * max(out["P2"]["tc"][f][0], out["P3v1"]["tc"][f][0]) and out["P3"]["tc"][f][0] > 3]
json.dump(rep, open(B + "phase3_camera/qc/temporal_summary.json", "w"), indent=1); print(json.dumps(rep, indent=1))
