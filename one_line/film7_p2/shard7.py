"""Stage 7 / Iteration 2 — S7: the shards become objects in a lit space.

A light sits just above-left of the lens (a projector): each shard throws its exact silhouette onto the far grid
wall, offset by its depth — nearer shards throw further — so depth is legible even when the camera is still.
  A  CARDS: the shards are paper cards with thickness (sides shaded), popping to depth on springs, flattening into
     print as the mark converges; footage still flashes on the half beats.
  B  PANES: the shards are panes holding footage all through the orbit (a dim exposure that flares on the beats),
     and the orbit weaves deeper between them.
  C  THE SHADOW COMES FIRST (round 2): the shards are already placed anamorphically (they form the mark only from the
     lock viewpoint). C puts the projector AT that viewpoint: whatever the orbit does to the scattered cards, their
     shadow on the far wall is always the finished mark. The mark exists as a shadow before its geometry catches up;
     at the lock the cards align in front of their own shadow, which then hides behind them and fades.
  0  Iteration 1."""
import numpy as np, skia
import ol, wl
from ol import PAPER, INK, PlanePath, PlaneImage, Extruded, fill, seg, ease_io, clamp01
from exp_d import scr_plane, SHARDS, F
from comp7 import spring
import v7

LIGHT_XY = (-430.0, -320.0)      # projector offset from the lens (world units, at the lens plane)
WALL_D = 9000.0
CARD = np.array([0.975, 0.972, 0.962])
SIDE = np.array([0.80, 0.79, 0.77])


def mode():
    return v7.V.get("shard", "0")


class WallShadow(PlanePath):
    def depth(self, cam):          # on the far wall, over the grid, under everything else
        return PlanePath.depth(self, cam) + 50.0


def shadow(path, dd, alpha, blur=6.0):
    if mode() == "C":                                  # the projector at the lock viewpoint: shadow = the mark
        return WallShadow(scr_plane(WALL_D), path, fill(INK, alpha, blur=blur), order=0)
    k = 1.0 / 9.0 - 1000.0 / dd
    m = skia.Matrix.Translate(LIGHT_XY[0] * k * F / 1000.0 * 1.0, LIGHT_XY[1] * k * F / 1000.0)
    p = skia.Path(); path.transform(m, p)
    return WallShadow(scr_plane(WALL_D), p, fill(INK, alpha, blur=6.0), order=0)


def shard_items(k, path, d, T_ORB, LOCK, foot_img=None, foot_rect=None):
    m = mode()
    if m not in ("A", "B", "C"):
        return []
    dd = SHARDS[k]
    pl = scr_plane(dd)
    i = "ABCD".index(k)
    u = spring(d, T_ORB[0] + 0.04 * i, 2.0, 0.45)
    out = []
    if u > 0:
        if m == "C":
            out.append(shadow(path, dd, 0.34 * min(1.0, u) * (1 - seg(d, LOCK - 0.15, LOCK + 0.2)), blur=1.5))
        else:
            out.append(shadow(path, dd, 0.15 * min(1.0, u)))
    if m in ("A", "C") and u > 0:
        flat = seg(d, 3.28, 3.6, ease_io)
        th = 70.0 * u * (1 - flat)
        if th > 0.5:
            out.append(Extruded(pl, path, th, CARD, SIDE, order=-9.5, fog=False))
        else:
            out.append(PlanePath(pl, path, fill(CARD), order=-9.5, fog=False))
    if m == "B" and foot_img is not None and T_ORB[0] < d < 3.4:
        a = 0.5 * clamp01(u) * (1 - seg(d, 3.0, 3.35))
        out.append(PlaneImage(pl, foot_img, foot_rect, clip=path, alpha=a, order=-9.5, fog=False))
    return out


ORB_B = {"yaw": [0, 0, -55, 30, 0, 0], "pit": [0, 0, 22, -12, 0, 0], "dst": [None, None, 1150, 1500, None, None],
         "rol": [0, 0, -10, 7, 0, 0]}
