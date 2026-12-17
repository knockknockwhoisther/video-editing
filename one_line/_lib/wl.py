"""ONE LINE world kit: the page, grids, standing footage panels with shadows, the orbit / chase camera,
page typography (type set ON a plane), measurement marks."""
import math, functools
import numpy as np, skia
import cx, ol
from ol import (Plane, PlanePath, PlaneImage, Ribbon, Extruded, Custom, Cam, fill, stroke, path_poly, text_path,
                floor_plane, PAPER, INK, RED, RULE, GREY, ARCHIVO, PLEX, SERIF_I)

PAGE = floor_plane(0.0)          # the page IS the floor: page (x, y) -> world (x, 0, -y)
SLANT = 62.2


def page_pt(x, y, h=0.0):
    """Page coords (+ height above the page, world units) -> world point."""
    return np.array([x, -h, -y], np.float64)


def orbit(target, yaw, pitch, dist, f, roll=0.0):
    """Camera looking at `target` (world) from distance `dist` along the view direction."""
    y, p = math.radians(yaw), math.radians(pitch)
    fwd = np.array([math.cos(p) * math.sin(y), math.sin(p), math.cos(p) * math.cos(y)])
    return Cam(np.asarray(target, np.float64) - fwd * dist, yaw, pitch, roll, f)


# ------------------------------------------------------------------ grid
@functools.lru_cache(maxsize=8)
def grid_paths(x0=-4000, x1=5000, y0=-40000, y1=4000, col=78, col_x0=72, rule=96, far_rule=480, page_y0=0, page_y1=1920):
    v = skia.Path()
    k0 = int(math.floor((x0 - col_x0) / col)); k1 = int(math.ceil((x1 - col_x0) / col))
    for k in range(k0, k1 + 1):
        x = col_x0 + k * col
        v.moveTo(x, y0); v.lineTo(x, y1)
    h = skia.Path()
    y = y1
    while y > y0:
        h.moveTo(x0, y); h.lineTo(x1, y)
        y -= rule if page_y0 <= y <= page_y1 else far_rule
    return v, h


def grid_items(alpha=1.0, width=1.6, x0=-4000, x1=5000, y0=-40000, y1=4000, col=RULE, near_only=False):
    v, h = grid_paths(x0, x1, y0, y1)
    if alpha <= 0.01:
        return []
    return [PlanePath(PAGE, v, stroke(col, width, alpha), bounds=(x0, y0, x1 - x0, y1 - y0), anchor=(540, 900), order=400),
            PlanePath(PAGE, h, stroke(col, width, alpha * 0.6), bounds=(x0, y0, x1 - x0, y1 - y0), anchor=(540, 900), order=400)]


# ------------------------------------------------------------------ type on a plane
def type_path(text, size, wght=900, wdth=62, tracking=0.0, font=ARCHIVO):
    return text_path(text, font, float(size), wght, wdth, tracking)


def set_type(plane, text, x, y, size, color=INK, wght=900, wdth=62, tracking=0.0, font=ARCHIVO, anchor=(0, 1),
             alpha=1.0, order=-5, clip=None):
    """Type set on a plane: (x, y) = anchor point; anchor (0..1, 0 = cap top .. 1 = baseline)."""
    path, w, cap, _ = text_path(text, font, float(size), wght, wdth, tracking)
    dx = x - anchor[0] * w
    dy = y + (1 - anchor[1]) * cap
    p = skia.Path(); p.addPath(path, dx, dy)
    if clip is not None:
        p = skia.Op(p, clip, skia.PathOp.kIntersect_PathOp) or skia.Path()
    return PlanePath(plane, p, fill(color, alpha), order=order), (dx, dy - cap, w, cap)


def mono_on(plane, text, x, y, size=22, color=INK, alpha=1.0, anchor=(0, 0), chars=None, order=-6, font=PLEX):
    if chars is not None:
        text = text[:max(0, int(chars))]
    if not text:
        return None
    path, w, cap, _ = text_path(text, font, float(size))
    p = skia.Path(); p.addPath(path, x - anchor[0] * w, y + (1 - anchor[1]) * cap)
    return PlanePath(plane, p, fill(color, alpha), order=order)


# ------------------------------------------------------------------ standing footage panels
def standing_plane(x, z, h, yaw_deg=0.0, base_y=0.0):
    """Vertical plane whose plane-(0,0) is the TOP-LEFT of a panel of height h standing on the floor at
    world (x, base_y, z); plane x runs along the panel's width (direction rotated by yaw from +x)."""
    a = math.radians(yaw_deg)
    ex = np.array([math.cos(a), 0.0, -math.sin(a)])
    return Plane((x, base_y - h, z), ex, (0, 1, 0))


def shard_clip(w, h, slant=SLANT, lean=+1):
    """Parallelogram (the logo's shard geometry) inside a w x h box: vertical edges slanted at `slant` degrees."""
    d = h / math.tan(math.radians(slant))
    if lean > 0:
        pts = [(d, 0), (w, 0), (w - d, h), (0, h)]
    else:
        pts = [(0, 0), (w - d, 0), (w, h), (d, h)]
    return path_poly(np.array(pts, float))


def shadow_item(plane, w, h, light=(-0.55, 1.0, 0.45), alpha=0.08, blur=60.0, floor_y=0.0, order=200):
    """Soft shadow of a standing panel on the floor (light direction world vector, pointing down)."""
    L = np.asarray(light, float)
    tl, tr = plane.point(0, 0), plane.point(w, 0)
    bl, br = plane.point(0, h), plane.point(w, h)
    k = (floor_y - tl[1]) / L[1]
    tl2, tr2 = tl + L * k, tr + L * ((floor_y - tr[1]) / L[1])
    quad = [bl, br, tr2, tl2]
    pg = np.array([[q[0], -q[2]] for q in quad])
    return PlanePath(floor_plane(floor_y), path_poly(pg), fill(INK, alpha, blur=blur), order=order)


def panel_items(plane, img, w, h, clip=None, cf=None, shadow=True, edge=None, order=0.0, light=(-0.55, 1.0, 0.45),
                shadow_alpha=0.07, rect=None):
    if clip is None:
        clip = path_poly(ol.rect_poly(0, 0, w, h))
    out = [PlaneImage(plane, img, rect or (0, 0, w, h), clip=clip, color_filter=cf, order=order)]
    if edge is not None:
        p = clip if clip is not None else path_poly(ol.rect_poly(0, 0, w, h))
        out.append(PlanePath(plane, p, stroke(edge[0], edge[1]), bounds=(0, 0, w, h), order=order - 1))
    if shadow:
        out.append(shadow_item(plane, w, h, light=light, alpha=shadow_alpha))
    return out


def cover_rect(img_w, img_h, w, h, cx_=0.5, cy_=0.5, zoom=1.0):
    """Rect (in panel coords) to draw an img_w x img_h image so it covers a w x h panel around (cx_, cy_)."""
    s = max(w / img_w, h / img_h) * zoom
    iw, ih = img_w * s, img_h * s
    x = w / 2 - cx_ * iw
    y = h / 2 - cy_ * ih
    x = min(0, max(w - iw, x)); y = min(0, max(h - ih, y))
    return (x, y, iw, ih)


# ------------------------------------------------------------------ marks
def tick_items(plane, p, tangent, length=34, width=2.4, col=INK, alpha=1.0, order=-7):
    n = np.array([-tangent[1], tangent[0]])
    a, b = np.asarray(p) - n * length / 2, np.asarray(p) + n * length / 2
    return PlanePath(plane, path_poly(np.array([a, b]), close=False), stroke(col, width, alpha), order=order)


def crop_marks(plane, rect, col=INK, alpha=1.0, gap=10, arm=26, width=2.0, order=-4):
    x, y, w, h = rect
    p = skia.Path()
    for (cx_, cy_, sx, sy) in [(x, y, -1, -1), (x + w, y, 1, -1), (x + w, y + h, 1, 1), (x, y + h, -1, 1)]:
        p.moveTo(cx_ + sx * gap, cy_); p.lineTo(cx_ + sx * (gap + arm), cy_)
        p.moveTo(cx_, cy_ + sy * gap); p.lineTo(cx_, cy_ + sy * (gap + arm))
    return PlanePath(plane, p, stroke(col, width, alpha), order=order)


# ------------------------------------------------------------------ hinged page elements (the page standing up)
def hinge_plane(y_hinge, theta_deg, lift=0.0):
    """A copy of the page plane, rotated about the horizontal page line y = y_hinge by theta (0 = flat on
    the page, 90 = standing up, its top pointing to the sky).  Use the SAME page coordinates on it."""
    th = math.radians(theta_deg)
    ey = np.array([0.0, math.sin(th), -math.cos(th)])
    O = np.array([0.0, -lift, -y_hinge]) - ey * y_hinge
    return Plane(O, (1, 0, 0), ey)
