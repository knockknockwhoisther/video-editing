import json, sys, numpy as np
from charts import chart, RED, INK, GREY
A = "/home/user/superbike_project/one_line/stage7/iteration_03/phase3_camera/audit/"
tag = sys.argv[1] if len(sys.argv) > 1 else "p2"
c = json.load(open(A + f"cam_curves_{tag}.json"))
t = np.array([r["t"] for r in c]); g = lambda k: np.array([r[k] for r in c])
fl = json.load(open(A + f"flow_{tag}.json")) if len(sys.argv) < 3 else None
panels = []
if fl:
    ft = np.array([r["t"] for r in fl])
    panels.append(([(ft, [r["med"] for r in fl], INK, 2, "median px/frame"), (ft, [r["p90"] for r in fl], RED, 2, "p90")],
                   "ON-SCREEN MOTION (optical flow of the rendered film, px per frame at 1080 wide)", (0, 160)))
panels += [
    ([(t, g("ang"), RED, 2, "view rotation deg/s"), (t, np.degrees(np.arctan(g("rel"))), INK, 2, "translation (deg/s equiv.)")],
     "CAMERA: rotation and translation speed", (0, 400)),
    ([(t, g("zoom") * 100, INK, 2, "zoom %/s (d ln f)"), (t, g("rollr"), RED, 2, "roll deg/s")], "CAMERA: zoom and roll rate", (-300, 300)),
    ([(t, g("roll"), RED, 2, "roll deg"), (t, (g("f") - 1000) / 20, INK, 2, "(f-1000)/20")], "CAMERA: roll angle and focal length", (-20, 30)),
    ([(t, np.sign(g("jerk")) * np.log10(1 + np.abs(g("jerk"))), INK, 1, "sign*log10(1+|jerk|) of image-motion proxy")],
     "CAMERA: jerk (abrupt changes of acceleration)", (-7, 7)),
]
chart(A + f"camera_curves_{tag}.png", panels, title=f"ONE LINE — camera and motion curves ({tag})")
print("ok")
