"""Iteration 2B: film-wide motion review without rendering the film.
Renders frame PAIRS (t, t + 1/30) of the current film7 code at quarter scale every STEP seconds, measures the
image motion between them with dense optical flow (Farneback), and does the same on the final v1 film.
Output: motion_curves.png (median and 90th-percentile flow, px/frame at 1080 wide) with the seams marked, and
motion_curves.csv.
python3 stage7/iteration_02b_filmmaking/motion_review.py [STEP] [T0] [T1]"""
import os, sys, subprocess, csv
STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
T0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.05
T1 = float(sys.argv[3]) if len(sys.argv) > 3 else 24.9
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.argv = ["run7", "--scale", "0.25", "--iter", "iteration_02b_filmmaking"]
sys.path.insert(0, os.path.join(ROOT, "film7"))
import numpy as np  # noqa: E402
import cv2  # noqa: E402
import run7  # noqa: E402
import tl  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 270, 480


def flow_mag(a, b):
    g = [cv2.cvtColor((np.clip(x, 0, 1) * 255).astype(np.uint8) if x.dtype != np.uint8 else x, cv2.COLOR_RGB2GRAY) for x in (a, b)]
    f = cv2.calcOpticalFlowFarneback(g[0], g[1], None, 0.5, 4, 21, 3, 5, 1.1, 0)
    m = np.hypot(f[..., 0], f[..., 1]) * (1080.0 / W)
    return float(np.median(m)), float(np.percentile(m, 90))


def ours(t):
    a = run7.film_frame(t)[..., :3]
    b = run7.film_frame(t + 1 / 30)[..., :3]
    a = cv2.resize(np.asarray(a, np.float32), (W, H), interpolation=cv2.INTER_AREA)
    b = cv2.resize(np.asarray(b, np.float32), (W, H), interpolation=cv2.INTER_AREA)
    return flow_mag(a, b)


def v1(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", run7.FINAL, "-frames:v", "2", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-"], capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return flow_mag(fr[0], fr[1]) if len(fr) >= 2 else (0.0, 0.0)


def chart(rows, out):
    PW, PH, ML, MB, MT = 1800, 640, 70, 60, 40
    im = Image.new("RGB", (PW, PH), (238, 236, 230))
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype(run7.FONT, 16)
    except Exception:
        font = None
    ymax = max(60.0, max(max(r[3], r[4]) for r in rows) * 1.05)
    X = lambda t: ML + (t / 25.0) * (PW - ML - 20)
    Y = lambda v: PH - MB - (min(v, ymax) / ymax) * (PH - MB - MT)
    for v in range(0, int(ymax) + 1, 10):
        d.line([(ML, Y(v)), (PW - 20, Y(v))], fill=(207, 203, 193), width=1)
        d.text((10, Y(v) - 8), f"{v}", fill=(20, 20, 20), font=font)
    seams = [("DROP", tl.DROP), ("S2|3", tl.SEAM_23), ("PORTAL", tl.PORTAL), ("S4|5", tl.SEAM_45), ("S5|6", tl.SEAM_56),
             ("S6|7", tl.SEAM_67), ("LOCK", tl.LOCK)]
    for lab, t in seams:
        d.line([(X(t), MT), (X(t), PH - MB)], fill=(20, 20, 20), width=1)
        d.text((X(t) + 4, MT - 2), lab, fill=(20, 20, 20), font=font)
    for col, idx, w in (((150, 150, 150), 3, 2), ((150, 150, 150), 1, 1), ((225, 6, 60), 4, 3), ((225, 6, 60), 2, 1)):
        pts = [(X(r[0]), Y(r[idx])) for r in rows]
        d.line(pts, fill=col, width=w)
    for s in range(0, 26):
        d.text((X(s) - 6, PH - MB + 8), f"{s}", fill=(20, 20, 20), font=font)
    d.text((ML, PH - 26), "image motion, px/frame at 1080 wide (thick: 90th percentile, thin: median).  grey = final v1 film, "
           "red = current It2B code", fill=(20, 20, 20), font=font)
    im.save(out)


if __name__ == "__main__":
    rows = []
    for t in np.arange(T0, T1, STEP):
        a, b = ours(float(t))
        c, e = v1(float(t))
        rows.append((float(t), c, a, e, b))      # t, v1 median, ours median, v1 p90, ours p90
        print(f"{t:6.2f}  v1 {c:6.1f} {e:6.1f}   2B {a:6.1f} {b:6.1f}", flush=True)
    with open(os.path.join(HERE, "motion_curves.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["t", "v1_median", "it2b_median", "v1_p90", "it2b_p90"]); w.writerows(rows)
    chart(rows, os.path.join(HERE, "comparison_frames", "motion_curves.png"))
    print("done")
