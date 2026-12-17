"""Stage 7 / Iteration 2 — light and the line's material.

Black world (v7 "corr"):
  B2 B, round 2: the head's pool shrinks to a tight hot spot (the B disc read as a spotlight cliché); the light lives
     in the emissive floor glow, the wall reveal and the reflections.
  A  PANELS ARE LIGHTS: every footage wall throws a pool of its own light onto the glass floor; haze at the horizon.
  B  THE LINE IS THE LIGHT: the corridor is unlit; the red line's head is the only source. Walls are revealed (and
     tinted) as it passes, a red pool travels with it on the glass, the line carries a hot core and blooms.
  C  A + B.
  0  Iteration 1 (glass only).
Line material (v7 "line" = 1): on paper a lacquer sheen (lighter core) — on black an emissive core + bloom."""
import math
import numpy as np, skia, cv2
import cx, ol, wl
from ol import RED, BLACK, PlanePath, PlaneImage, Ribbon, fill, line_items, seg
from page7 import FloorPath
import v7

HOT = np.array([1.0, 0.55, 0.62])           # the core of the line on black: red pushed toward white
SHEEN = np.array([0.98, 0.40, 0.50])        # the lacquer highlight of the line on paper


def corr_mode():
    return v7.V.get("corr", "0")


def line_on():
    return v7.on("line", "1")


# ------------------------------------------------------------------ the line's material
def sheen_items(lp, s0, s1, width, normals, order):
    if not line_on() or s1 <= s0:
        return []
    return line_items(lp, s0, s1, width * 0.24, SHEEN, normals=normals, chunk=220.0, order=order - 0.15, alpha=0.6)


def core_items(lp, s0, s1, width, normals, order, chunk=220.0):
    if not line_on() or s1 <= s0:
        return []
    return line_items(lp, s0, s1, width * 0.3, HOT, normals=normals, chunk=chunk, order=order - 0.15, alpha=0.9)


def bloom(img, strength=0.9, radius=26.0):
    """Red-only bloom: the line (and only the line) radiates into the black."""
    if not line_on():
        return img
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    m = np.clip((r - np.maximum(g, b)) * 1.6, 0, 1) * r
    s = cx.S
    gl = cv2.GaussianBlur(m, (0, 0), radius * s) * 0.65 + cv2.GaussianBlur(m, (0, 0), radius * 0.3 * s) * 0.35
    add = gl[..., None] * np.array([1.0, 0.10, 0.22], np.float32) * strength
    return 1 - (1 - img) * (1 - np.clip(add, 0, 1))                   # screen


# ------------------------------------------------------------------ the corridor's light
class FloorLight(FloorPath):
    """Light on the glass: additive, sorted with the floor."""

    def depth(self, cam):
        return PlanePath.depth(self, cam) if self._drawing else 4.5e8


def _cf(k, tint=(0.0, 0.0, 0.0)):
    m = [k + tint[0], 0, 0, 0, 0, 0, k + tint[1], 0, 0, 0, 0, 0, k + tint[2], 0, 0, 0, 0, 0, 1, 0]
    return skia.ColorFilters.Matrix([float(v) for v in m])


def pool(center_page, radius, col, alpha):
    sh = skia.GradientShader.MakeRadial(skia.Point(float(center_page[0]), float(center_page[1])), float(radius),
                                        [skia.Color4f(float(col[0]), float(col[1]), float(col[2]), float(alpha)).toColor(),
                                         skia.Color4f(float(col[0]), float(col[1]), float(col[2]), 0.0).toColor()])
    p = skia.Paint(AntiAlias=True); p.setShader(sh); p.setBlendMode(skia.BlendMode.kPlus)
    path = skia.Path(); path.addCircle(float(center_page[0]), float(center_page[1]), float(radius))
    return FloorLight(wl.PAGE, path, p, order=0)


def light_corridor(items, head, t, line_samples=None, line_w=None):
    """Post-process the corridor's items for the chosen light. head: world point of the line's head."""
    mode = corr_mode()
    if mode not in ("A", "B", "B2", "C"):
        return items
    out = list(items)
    lit_b = mode in ("B", "B2", "C")
    if lit_b:
        # the line emits along everything it has drawn; older stretches are cooler. Walls are lit by the nearest
        # emitting stretch: the head reveals the corridor as it passes.
        src = np.asarray(line_samples, float) if line_samples is not None else head[None]
        wts = np.asarray(line_w, float) if line_w is not None else np.ones(1)
        hp = np.array([head[0], -head[2]])
        for it in items:
            if isinstance(it, PlaneImage) and getattr(it, "_wall", False):
                c = it.plane.point(*it.anchor)
                d2 = (((src - c[None]) * np.array([1, 0.5, 1])) ** 2).sum(1)
                e = float((wts * np.exp(-d2 / 1500.0 ** 2)).max())
                k = 0.2 + 0.9 * e
                spill = (0.035 if mode == "B2" else 0.07) * e      # It2B: walls are revealed, barely tinted
                if getattr(it, "_exit", False):            # the window hands over to S5 neutral: no seam jump
                    v = seg(t, 12.15, 12.55)
                    k, spill = k + (1 - k) * v, spill * (1 - v)
                it.cf = _cf(k, (spill, -spill * 0.5, -spill * 0.3))
        fade = 1 - seg(t, 12.3, 12.7)                      # S5 has no corridor light: hand over without a jump
        if fade > 0:
            if mode == "B2":      # round 2: a tight hot spot under the head, not a spotlight disc
                out.append(pool(hp, 260.0, (1.0, 0.10, 0.25), 0.26 * fade))
            else:
                out.append(pool(hp, 620.0, (1.0, 0.08, 0.25), 0.40 * fade))
    if mode in ("A", "C"):
        import corridor as co
        ss, xs, zs = co.corridor()
        yb = co.WALL_H - co.WALL_BASE                    # plane y of the floor line under a wall
        for it in items:
            if not (isinstance(it, PlaneImage) and getattr(it, "_wall", False)):
                continue
            bw = it.clip.computeTightBounds().width()
            a, b = it.plane.point(0, yb), it.plane.point(bw, yb)
            mid = (a + b) / 2
            j = int(np.argmin((xs - mid[0]) ** 2 + (zs - mid[2]) ** 2))
            inward = np.array([xs[j] - mid[0], 0.0, zs[j] - mid[2]]); inward /= np.linalg.norm(inward) + 1e-9
            col = np.clip(np.asarray(it.img, np.float32).reshape(-1, 3).mean(0) * 1.5, 0, 1)
            q = [a, b, b + inward * 560, a + inward * 560]
            pg = np.array([[p[0], -p[2]] for p in q])
            m0, m1 = (pg[0] + pg[1]) / 2, (pg[2] + pg[3]) / 2
            lg = skia.GradientShader.MakeLinear([skia.Point(float(m0[0]), float(m0[1])), skia.Point(float(m1[0]), float(m1[1]))],
                                                [skia.Color4f(*map(float, col), 0.22 if mode == "A" else 0.10).toColor(),
                                                 skia.Color4f(*map(float, col), 0.0).toColor()])
            p = skia.Paint(AntiAlias=True); p.setShader(lg); p.setBlendMode(skia.BlendMode.kPlus)
            out.append(FloorLight(wl.PAGE, ol.path_poly(pg), p, order=0))
    return out


def haze(img, cam, amount):
    """A faint luminous band at the horizon (A/C): distance made visible without greying the black."""
    if amount <= 0:
        return img
    h = img.shape[0]
    far = cam.pos + cam.fwd * 1e6 * np.array([1, 0, 1])
    try:
        hy = float(cam.proj(far)[1])
    except Exception:
        return img
    y = np.arange(h, dtype=np.float32)[:, None, None]
    band = np.exp(-((y - hy) / (h * 0.10)) ** 2) * amount
    return img + band * np.array([0.30, 0.29, 0.28], np.float32) * (1 - img)
