"""S4 frame: the black corridor, rendered with the whole line from the paper world.
Stage 7: the black world gets a material — a glass floor carrying a soft reflection of the walls, the exit window
and the climbing line (comp7.glass_floor), under the grid and the line."""
import ol
from ol import BLACK
from tl import PORTAL
import paper
import corridor as co
import comp7

GLASS = 0.30


def render_black(cam, items, fog=co.BLACK_FOG, strength=GLASS):
    base = comp7.glass_floor(cam, items, fog, strength=strength, blur_design=6.0, bg=BLACK)
    return comp7.render_over(cam, items, base, fog=fog)


def _frame(t):
    g = paper.geometry()
    sh = paper.head_s(t)
    return render_black(co.camera(t), co.black_items(t, g["lp"], sh, max(0.0, g["s_V"] - 2600), g["s_floor_end"]))


def frame(t):
    if t < PORTAL + 0.35:
        return ol.mblur(_frame, t, n=9, shutter=0.5 / 30)
    return ol.mblur(_frame, t, n=6, shutter=0.35 / 30)       # the bend: less smear, clearer walls
