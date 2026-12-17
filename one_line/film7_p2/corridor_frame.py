"""S4 frame: the black corridor, rendered with the whole line from the paper world.
Stage 7: the black world gets a material — a glass floor carrying a soft reflection of the walls, the exit window
and the climbing line (comp7.glass_floor), under the grid and the line.
Iteration 2: light (light7): the corridor's light treatment, the line's emissive core and red bloom."""
import numpy as np
import ol
from ol import BLACK
from tl import PORTAL
import paper
import corridor as co
import comp7, light7

GLASS = 0.30


def render_black(cam, items, fog=co.BLACK_FOG, strength=GLASS):
    base = comp7.glass_floor(cam, items, fog, strength=strength, blur_design=6.0, bg=BLACK)
    return comp7.render_over(cam, items, base, fog=fog)


def _frame(t):
    g = paper.geometry()
    sh = paper.head_s(t)
    s_from = max(0.0, g["s_V"] - 2600)
    items = co.black_items(t, g["lp"], sh, s_from, g["s_floor_end"])
    sf = min(sh, g["s_floor_end"])
    items += light7.core_items(g["lp"], s_from, sf, 12.0, (0, -1, 0), -4, chunk=260.0)
    import crest7
    if sh > g["s_floor_end"] and not crest7.line_on_steps(t):
        items += light7.core_items(g["lp"], g["s_floor_end"] - 2, sh, 12.0, (0, 0, 1), -4, chunk=200.0)
    head = g["lp"].at(sh)
    ss = np.arange(max(s_from, sh - 6000), sh, 150.0)
    smp = np.array([g["lp"].at(x) for x in ss]) if len(ss) else head[None]
    wts = np.exp(-(sh - ss) / 3500.0) if len(ss) else np.ones(1)
    import cine7
    if cine7.on() and len(ss):
        wts = np.exp(-(sh - ss) / 1600.0)          # It2B: light falls off faster behind the head
    if light7.corr_mode() in ("B", "B2", "C") and t < 12.7:          # the floor glows along the line (emission, not a spotlight)
        import cine7
        if cine7.on():         # It2B: red concentrated where the line is hot — a short, narrow glow behind the head
            items += ol.line_items(g["lp"], max(s_from, sh - 1800), sf, 150.0, (0.75, 0.03, 0.18), normals=(0, -1, 0),
                                   chunk=300.0, order=-2.5, alpha=0.16 * (1 - ol.seg(t, 12.3, 12.7)), blur=45)
        else:
            items += ol.line_items(g["lp"], max(s_from, sh - 5000), sf, 300.0, (0.75, 0.03, 0.18), normals=(0, -1, 0),
                                   chunk=500.0, order=-2.5, alpha=0.14 * (1 - ol.seg(t, 12.3, 12.7)), blur=80)
    items = light7.light_corridor(items, head, t, smp, wts)
    cam = co.camera(t)
    img = render_black(cam, items)
    if light7.corr_mode() in ("A", "C"):
        img = light7.haze(img, cam, 0.10 if light7.corr_mode() == "A" else 0.06)
    return light7.bloom(img, 0.7)


def frame(t):
    if t < PORTAL + 0.35:
        return ol.mblur(_frame, t, n=9, shutter=0.5 / 30)
    return ol.mblur(_frame, t, n=6, shutter=0.35 / 30)       # the bend: less smear, clearer walls
