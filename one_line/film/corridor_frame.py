"""S4 frame: the black corridor, rendered with the whole line from the paper world."""
import ol
from ol import BLACK, render
from tl import PORTAL
import paper
import corridor as co


def _frame(t):
    g = paper.geometry()
    sh = paper.head_s(t)
    return render(co.camera(t), co.black_items(t, g["lp"], sh, max(0.0, g["s_V"] - 2600), g["s_floor_end"]),
                  BLACK, fog=co.BLACK_FOG)


def frame(t):
    if t < PORTAL + 0.35:
        return ol.mblur(_frame, t, n=9, shutter=0.5 / 30)
    return ol.mblur(_frame, t, n=6, shutter=0.35 / 30)       # the bend: less smear, clearer walls
