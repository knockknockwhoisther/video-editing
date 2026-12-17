"""Compare the S1 bike cut-out (exp_a.bike_rgba) from the 640 media and the 1080p media: alpha IoU at 640 scale."""
import os, sys, numpy as np, cv2
mode = sys.argv[1]
sys.argv = ["run7", "--scale", "1.0", "--iter", "scratch"]
sys.path.insert(0, "/home/user/superbike_project/one_line/film7")
import run7, ol, exp_a  # noqa
sts = np.arange(665.32, 669.0, 0.25)
out = []
for st in sts:
    img = ol.grade_red(ol.frame(exp_a.SA, exp_a.SZ, st), keep=0.25)
    a = exp_a.bike_rgba(st, img)[..., 3].astype(np.float32) / 255
    if a.shape[1] != 640:
        a = cv2.resize(a, (640, 268), interpolation=cv2.INTER_AREA)
    out.append(a)
np.save(f"tests/matte_{mode}.npy", np.array(out))
