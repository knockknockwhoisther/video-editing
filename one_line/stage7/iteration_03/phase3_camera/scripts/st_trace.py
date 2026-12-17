"""3C: every footage read, with the source time the code ASKED for (before the window clamp), per reel frame.
Draw calls disabled.  python3 st_trace.py W N -> audit/st_trace_W.jsonl"""
import os, sys, json, traceback
w, n = int(sys.argv[1]), int(sys.argv[2])
sys.argv = ["run7", "--scale", "0.25", "--iter", "scratch"]
sys.path.insert(0, "/home/user/superbike_project/one_line/film7")
import run7, ol, comp7, cx
REC = []
_s8, _s = cx.src_u8, cx.src
def site():
    for fr in reversed(traceback.extract_stack()[:-2]):
        b = os.path.basename(fr.filename)
        if b not in ("cx.py", "ol.py", "st_trace.py"):
            return f"{b}:{fr.lineno}"
def src_u8(a, z, t, smooth=False):
    REC.append((round(a, 3), round(z, 3), round(float(t), 4), site())); return _s8(a, z, t, smooth)
def src(a, z, t, smooth=False):
    REC.append((round(a, 3), round(z, 3), round(float(t), 4), site())); return _s(a, z, t, smooth)
cx.src_u8, cx.src = src_u8, src
ol.frame = lambda a, z, t, smooth=False: src_u8(a, z, t, smooth)
for cls in (ol.PlanePath, ol.PlaneImage, ol.Ribbon, ol.Extruded, ol.Custom, ol.Screen, comp7.PaperFloor):
    cls.draw = lambda self, r: None
out = open(f"/home/user/superbike_project/one_line/stage7/iteration_03/phase3_camera/audit/st_trace_p3_{w}" + os.environ.get("TAG", "") + ".jsonl", "w")
F0, F1 = int(os.environ.get("F0", 0)), int(os.environ.get("F1", 750))
for f in range(F0 + w, F1, n):
    REC.clear()
    try:
        run7.film_frame(f / 30); err = None
    except Exception as e:
        err = repr(e)[:200]
    out.write(json.dumps({"f": f, "reads": sorted(set(REC)), "err": err}) + "\n"); out.flush()
