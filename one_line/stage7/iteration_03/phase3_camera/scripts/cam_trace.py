"""3A: record every camera the film renders through, per frame (draw calls disabled -> fast).
python3 cam_trace.py WORKER NWORKERS  -> audit/cam_trace_W.jsonl"""
import os, sys, json
w, n = int(sys.argv[1]), int(sys.argv[2])
sys.argv = ["run7", "--scale", "0.25", "--iter", "scratch"]
sys.path.insert(0, "/home/user/superbike_project/one_line/film7")
import run7, ol, comp7
REC = []
_init = ol.Renderer.__init__
def init(self, cam, bg, fog=None):
    _init(self, cam, bg, fog)
    REC.append([round(float(v), 4) for v in (*cam.pos, cam.yaw, cam.pitch, cam.roll, cam.f_design)])
ol.Renderer.__init__ = init
for cls in (ol.PlanePath, ol.PlaneImage, ol.Ribbon, ol.Extruded, ol.Custom, ol.Screen, comp7.PaperFloor):
    cls.draw = lambda self, r: None
import cine7
out = open(f"/home/user/superbike_project/one_line/stage7/iteration_03/phase3_camera/audit/cam_trace_{w}.jsonl", "w")
for f in range(w, 750, n):
    t = f / 30
    REC.clear()
    try:
        run7.film_frame(t)
        err = None
    except Exception as e:
        err = repr(e)[:200]
    out.write(json.dumps({"f": f, "t": t, "wt": cine7.warp(t), "cams": REC[:], "err": err}) + "\n"); out.flush()
