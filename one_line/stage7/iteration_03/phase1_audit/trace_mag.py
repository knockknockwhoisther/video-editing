"""Phase 1 audit: run the live film7 timeline frame by frame with instrumentation (no frames written).
Logs every footage read (cx.src_u8 <- ol.frame) and every PlaneImage draw (screen magnification per image px,
projected on-screen area) with the code site that made it.  Output: one JSONL per worker.
  python3 trace_footage.py J N [SCALE]"""
import os, sys, json, inspect
J, N = int(sys.argv[1]), int(sys.argv[2])
SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 0.25
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))           # one_line/
sys.argv = ["run7", "--scale", str(SCALE), "--iter", "scratch"]
sys.path.insert(0, os.path.join(ROOT, "film7"))
import numpy as np, cv2  # noqa
import run7, ol, cx  # noqa

SKIP = ("/ol.py", "/cx.py", "/core.py", "trace_footage.py", "/comp7.py")


def site(skip_extra=()):
    for fr in inspect.stack()[2:]:
        fn = fr.filename
        if fn.endswith(SKIP + tuple(skip_extra)) or "site-packages" in fn or fn.startswith("<"):
            continue
        return f"{os.path.basename(fn)}:{fr.lineno}:{fr.function}"
    return "?"


CUR = {"f": None, "reads": [], "draws": []}
_src = cx.src_u8


def src_u8(a, z, t, smooth=False):
    CUR["reads"].append([round(a, 3), round(z, 3), round(float(min(max(t, a), z)), 4), bool(smooth), site()])
    return _src(a, z, t, smooth)


cx.src_u8 = src_u8
TAG = {}                                          # id(array) -> (shot a, z, source t); arrays kept alive per frame


def tag(out, src):
    k = TAG.get(id(src))
    if k is not None:
        TAG[id(out)] = (k[0], k[1], k[2], out)
    return out


def wrap(mod, name):
    f0 = getattr(mod, name)

    def g(img, *a, **k):
        return tag(f0(img, *a, **k), img)
    setattr(mod, name, g)


def src_tagged(a, z, t, smooth=False):
    out = src_u8(a, z, t, smooth)
    TAG[id(out)] = (a, z, round(float(min(max(t, a), z)), 4), out)
    return out


cx.src_u8 = src_tagged
import corridor, exp_c, exp_a  # noqa
wrap(ol, "grade_red"); wrap(ol, "grade_film"); wrap(corridor, "grade_black"); wrap(exp_c, "grade")
_bk = exp_a.bike_rgba
exp_a.bike_rgba = lambda st, graded: tag(_bk(st, graded), graded)
_init = ol.PlaneImage.__init__


def pi_init(self, *a, **k):
    _init(self, *a, **k)
    self._site = site()
    k = TAG.get(id(self.img))
    self._shot = (k[0], k[1], k[2]) if k else None


ol.PlaneImage.__init__ = pi_init
_draw = ol.PlaneImage.draw
OW, OH = ol.OW, ol.OH


def pi_draw(self, r):
    try:
        x, y, w, h = self.rect
        img = self.img
        iw, ih = (img.width(), img.height()) if hasattr(img, "width") and callable(img.width) else (img.shape[1], img.shape[0])
        uu = np.linspace(0.02, 0.98, 9)
        U, V = np.meshgrid(uu, uu); U, V = U.ravel(), V.ravel()
        P0 = r.cam.to_cam(self.plane.point(x + U * w, y + V * h))
        P1 = r.cam.to_cam(self.plane.point(x + U * w + 1.0, y + V * h))
        ok = (P0[:, 2] > r.cam.near) & (P1[:, 2] > r.cam.near)
        mags = []
        if ok.any():
            q0 = r.cam.proj_c(P0[ok]); q1 = r.cam.proj_c(P1[ok])
            on = (q0[:, 0] >= 0) & (q0[:, 0] <= OW) & (q0[:, 1] >= 0) & (q0[:, 1] <= OH)
            mags = (np.linalg.norm(q1 - q0, axis=1)[on] * w / iw / SCALE).tolist()
        if not mags:
            return _draw(self, r)
        mag = float(np.median(mags)); magx = float(np.max(mags))
        cs = np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], float)
        P = r.cam.to_cam(self.plane.point(cs[:, 0], cs[:, 1]))
        area = 0.0
        if (P[:, 2] > r.cam.near).all():
            q = r.cam.proj_c(P).astype(np.float32)
            fr_ = np.array([[0, 0], [OW, 0], [OW, OH], [0, OH]], np.float32)
            try:
                a_, _ = cv2.intersectConvexConvex(q, fr_)
                area = float(a_) / (OW * OH)
            except Exception:
                area = -1
        else:
            area = -1                                    # partly behind the camera: visible, clipped
        if area == 0 or getattr(self, "_shot", None) is None:
            return _draw(self, r)
        CUR["draws"].append([getattr(self, "_shot", None), getattr(self, "_site", "?"), iw, ih, round(mag, 3), round(area, 4), round(magx, 3), len(mags),
                             round(float(self.alpha), 3)])
    except Exception as e:  # never break the render
        CUR["draws"].append(["ERR " + repr(e)[:80]])
    return _draw(self, r)


ol.PlaneImage.draw = pi_draw
out = open(os.path.join(HERE, "logs", f"mag_{J}of{N}.jsonl"), "a")
done = set()
p = os.path.join(HERE, "logs", f"mag_{J}of{N}.jsonl")
if os.path.exists(p):
    for ln in open(p):
        try:
            done.add(json.loads(ln)["f"])
        except Exception:
            pass
for f in range(750):
    if f % N != J or f in done or f % 3:
        continue
    CUR["reads"], CUR["draws"] = [], []
    TAG.clear()
    import cine7
    run7.film_frame(f / 30)
    out.write(json.dumps({"f": f, "t": round(f / 30, 4), "tp": round(cine7.warp(f / 30), 4),
                          "reads": CUR["reads"], "draws": CUR["draws"]}) + "\n")
    out.flush()
print("done", J, N, flush=True)
