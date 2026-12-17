"""3A: camera curves of the film, evaluated straight from each sequence's camera function at 120 samples/s.
python3 cam_curves.py FILMDIR OUT.json      (FILMDIR = film7 or film7_p2)
Per sample: reel t, path t (TIME RELIEF warp), world, pos, yaw, pitch, roll, f, distance to the look target,
and derived per-second rates: view-direction angular speed (deg/s), translation speed relative to the target
distance (1/s ~ image motion of what is looked at), zoom rate (d ln f / dt), roll rate, and their derivatives
(acceleration, jerk) for spotting abrupt / weightless / linear moves."""
import os, sys, json, math
import numpy as np
FD, OUT = sys.argv[1], sys.argv[2]
sys.argv = ["run7", "--scale", "0.25", "--iter", "scratch"]
sys.path.insert(0, os.path.join("/home/user/superbike_project/one_line", FD))
import run7, cine7, tl, paper, corridor, typeworld, mark
def cam_at(t):
    wt = cine7.warp(t)
    if wt < tl.PORTAL:
        c, w = paper.camera(wt), "PAPER"
    elif wt < tl.SEAM_45:
        c, w = corridor.camera(wt), "CORRIDOR"
    elif wt < tl.SEAM_67:
        c, w = typeworld.camera(wt), "TYPE"
    else:
        c, w = mark.camera(mark.delta(wt)), "MARK"
    return wt, w, c
R = 120
ts = np.arange(0, 25 + 1e-9, 1 / R)
rows = []
for t in ts:
    wt, w, c = cam_at(float(t))
    rows.append(dict(t=float(t), wt=float(wt), world=w, pos=c.pos.tolist(), yaw=c.yaw, pitch=c.pitch, roll=c.roll,
                     f=c.f_design, fwd=c.fwd.tolist(), right=c.R[0].tolist()))
P = np.array([r["pos"] for r in rows]); Fw = np.array([r["fwd"] for r in rows])
f = np.array([r["f"] for r in rows]); roll = np.array([r["roll"] for r in rows])
dt = 1 / R
# angular speed of the view direction
cosang = np.clip((Fw[1:] * Fw[:-1]).sum(1), -1, 1)
ang = np.degrees(np.arccos(cosang)) / dt
ang = np.append(ang, ang[-1])
v = np.gradient(P, dt, axis=0)
speed = np.linalg.norm(v, axis=1)
# a scale for 'how far is what we look at': use 1500 world units as a nominal subject distance in every world
# (the worlds share units: the page is 1080 wide) -> relative speed ~ screen widths per second at f~1000
rel = speed / 1500.0
zoom = np.gradient(np.log(f), dt)
rollr = np.gradient(roll, dt)
# composite image-motion proxy (deg/s equivalent): angular + translation + zoom
img = ang + np.degrees(np.arctan(rel)) + 30 * np.abs(zoom)
acc = np.gradient(img, dt)
jerk = np.gradient(acc, dt)
for i, r in enumerate(rows):
    r.update(ang=float(ang[i]), speed=float(speed[i]), rel=float(rel[i]), zoom=float(zoom[i]), rollr=float(rollr[i]),
             img=float(img[i]), acc=float(acc[i]), jerk=float(jerk[i]))
    del r["fwd"], r["right"]
json.dump(rows, open(OUT, "w"))
print("ok", len(rows))
