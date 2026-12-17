"""EXPERIMENT C — TYPOGRAPHY AS ARCHITECTURE.
Black world. From high above, THROTTLE lies flat on the floor, set in paper white; the red line arrives and
underlines it. On sixteenths the letters hinge up and stand: eight monoliths, each face a window of footage,
sides in ink, hairline paper edges. The camera swoops down from the sky to the floor (crane + 90-degree turn),
tracks low along the foot of the letters, banks hard left, and follows the line as it loops out, lifts and
threads the counter of the O. Through the counter (a tunnel the depth of the letter) the next racing shot
waits; it opens to fill the frame."""
import os, math, functools
import numpy as np, skia
from scipy.interpolate import PchipInterpolator
import cx, ol, wl
from ol import (PAPER, INK, BLACK, RED, BEAT, SONG_DROP, ARCHIVO, PlanePath, PlaneImage, LinePath, Plane, Extruded,
                line_items, fill, stroke, path_poly, seg, ease_io, ease_expo_out, ease_expo_in, clamp01, render, Cam)
from wl import set_type, mono_on

NAME = "C_type_architecture"
S0 = SONG_DROP + 12 * BEAT           # song 19.07 (bar line)
DUR = 9 * BEAT                       # 5.49 s
GRAIN = 0.02
FOG = (BLACK, 5200.0, 1500.0)
PAPER_ON_BLACK = np.array([0.93, 0.925, 0.9])
SIDE = np.array([0.15, 0.148, 0.145])

WORD = "THROTTLE"
SIZE, WGHT, WDTH = 1500.0, 900, 75
DEPTH = 320.0
CLIPS = [(244.0, 248.6, 245.0), (244.0, 248.6, 246.0), (43.6, 48.4, 46.0), (449.4, 450.0, 449.45),
         (630.0, 636.0, 632.6), (753.4, 754.6, 753.6), (617.6, 622.0, 619.6), (112.0, 116.8, 114.0)]
FINAL = (488.0, 490.6, 489.1)        # the next racing shot, through the counter


@functools.lru_cache(maxsize=1)
def glyphs():
    gl, w = ol.glyph_paths(WORD, ARCHIVO, SIZE, WGHT, WDTH)
    return gl, w


@functools.lru_cache(maxsize=1)
def o_geom():
    gl, _ = glyphs()
    b = gl[3][1].computeTightBounds()
    return b.centerX(), -(b.top() + b.bottom()) / 2 * -1      # x centre, y centre (negative = up)


XO, YO = o_geom()          # YO is the plane-y of the counter centre (negative): world height -YO
ZF = 2000.0                # the plane of the next shot, behind the O
LY = YO + 160.0            # the line threads the counter low; the camera passes above it
CY = YO - 80.0
T_UP0 = 2 * BEAT - 0.25    # first letter stands


def t_up(i):
    return T_UP0 + i * BEAT / 4


def letter_plane(i, t):
    th = 90.0 * seg(t, t_up(i), t_up(i) + 0.42, ease_expo_out)
    return wl.hinge_plane(0.0, th), th


# ------------------------------------------------------------------ the line
@functools.lru_cache(maxsize=1)
def geometry():
    z_ul = -150.0                                       # the underline, just in front of the baseline
    pts = [(-3600, 0, z_ul), (XO - 1300, 0, z_ul)]
    loop = ol.catmull(np.array([(XO - 1300, 0, z_ul), (XO - 700, 0, z_ul - 40), (XO - 260, -10, -700),
                                (XO + 120, -60, -1150), (XO + 40, LY * 0.55, -700), (XO, LY, -260),
                                (XO, LY, 0.0), (XO, LY, DEPTH + 200), (XO, LY, ZF - 2.0)], float), 28)
    pts = np.vstack([np.array(pts, float), loop[1:]])
    lp = LinePath(pts, step=4.0)
    s_ul_end = float(np.linalg.norm(np.array(pts[1]) - np.array(pts[0])))
    return lp, s_ul_end


def head_s(t):
    lp, s_ul = geometry()
    if t < 0.15:
        return 0.0
    if t < 1.05:
        return s_ul * ease_expo_out((t - 0.15) / 0.9)
    # then it stays ahead of the camera
    return s_ul + (lp.length - s_ul) * seg(t, 2.6, 4.75, ease_io)


# ------------------------------------------------------------------ camera
_T = [0.0, 1.05, 2.15, 3.15, 3.85, 4.45, 4.75, DUR + 0.05]
_POS = np.array([(2550, -4700, 380), (3050, -4500, 380), (-700, -330, -950), (XO - 1350, -300, -820),
                 (XO - 120, CY - 140, -1600), (XO, CY, -250), (XO, CY, 450), (XO, CY, 700)], float)
_TGT = np.array([(3700, 0, 440), (4200, 0, 440), (1200, -420, -300), (XO + 300, -420, -200),
                 (XO, CY, 0), (XO, CY, 1200), (XO, CY, ZF), (XO, CY, ZF)], float)
_ROLL = [0.0, 0.0, 4.0, 3.0, -11.0, -2.0, 0.0, 0.0]
_F = [1000.0, 1000.0, 820.0, 820.0, 900.0, 760.0, 900.0, 1000.0]


def _pc(vals):
    return PchipInterpolator(_T, vals, axis=0)


_IP, _IT, _IR, _IF = _pc(_POS), _pc(_TGT), _pc(_ROLL), _pc(_F)


def camera(t):
    return Cam.look(_IP(t), _IT(t), float(_IR(t)), float(_IF(t)))


# ------------------------------------------------------------------ scene
def grade(img):
    return ol.grade_red(img, mono_tone=(0.95, 0.94, 0.91), contrast=1.18)


def _frame(t, ctx=None):
    cam = camera(t)
    items = wl.grid_items(alpha=1.0, width=1.6, col=np.array([0.15, 0.15, 0.145]), x0=-6000, x1=12000, y0=-6000, y1=6000)
    gl, w = glyphs()
    for i, (ch, path, x, a) in enumerate(gl):
        pl, th = letter_plane(i, t)
        b = path.computeTightBounds()
        a_, z_, st0 = CLIPS[i]
        st = min(z_, st0 + max(0.0, t - t_up(i)) * 0.9)
        k = seg(t, t_up(i) + 0.1, t_up(i) + 0.5)            # paper -> footage as the letter stands
        if th < 0.5:
            items.append(PlanePath(pl, path, fill(PAPER_ON_BLACK), order=50))
        else:
            rect = wl.cover_rect(640, 268, b.width(), b.height())
            rect = (b.left() + rect[0], b.top() + rect[1], rect[2], rect[3])
            face = {"img": grade(ol.frame(a_, z_, st)), "rect": rect}
            edge = (PAPER_ON_BLACK, 2.2) if (i != 3 or t < 4.15) else None      # no hairline on the O once it fills the frame
            items.append(Extruded(pl, path, DEPTH * math.sin(math.radians(th)), face, SIDE, edge=edge, order=0))
            if k < 1:
                items.append(PlanePath(pl.offset(-0.5), path, fill(PAPER_ON_BLACK, 1 - k), order=-0.5))
        # caption on the floor under each letter
        items.append(mono_on(wl.PAGE, f"{i + 1:02d} {ch}  SRC {ol.tc(st)}", x + 20, 230, 26, PAPER_ON_BLACK, 0.8,
                             chars=(t - 0.35 - i * 0.05) * 50, order=40))
    items.append(mono_on(wl.PAGE, "C / TYPOGRAPHIC — TYPE AS ARCHITECTURE", 0, 330, 26, PAPER_ON_BLACK, 0.55,
                         chars=(t - 0.2) * 50, order=40))
    # the next shot, waiting behind the O
    a_, z_, st0 = FINAL
    fw, fh = 1080.0 * 1.3, 1920.0 * 1.3
    fpl = Plane((XO - fw / 2, CY - fh / 2, ZF), (1, 0, 0), (0, 1, 0))
    if t > 3.2:
        img = grade(ol.frame(a_, z_, st0 + t * 0.7))
        items.append(PlaneImage(fpl, img, wl.cover_rect(640, 268, fw, fh, 0.56, 0.5),
                                clip=path_poly(ol.rect_poly(0, 0, fw, fh)), order=5))
        items.append(mono_on(fpl, f"SRC {ol.tc(st0 + t * 0.7)}", fw * 0.15 + 40, fh * 0.85 - 80, 28, PAPER_ON_BLACK, 0.9, order=4))
    # the line
    sh = head_s(t)
    lp, s_ul = geometry()
    if sh > 0:
        items += line_items(lp, 0.0, sh, 14.0, RED, normals=None, chunk=220.0, order=-6)
        items += line_items(lp, 0.0, sh, 34.0, RED, normals=None, chunk=220.0, order=-5, alpha=0.25, blur=12)
    return render(cam, items, BLACK, fog=FOG)


def frame(t, ctx=None):
    fast = 1.0 < t < 2.3 or 3.6 < t < 5.0
    n = 12 if 4.2 < t < 4.7 else (7 if fast else 4)
    return ol.mblur(_frame, t, n=n, shutter=0.5 / 30)


# ------------------------------------------------------------------ sound
def sound(path):
    s = cx.Sound(DUR, S0)
    A = cx.A
    # the underline: a fast pen stroke
    tt = np.arange(0, DUR, 1 / 60)
    hs = np.array([head_s(x) for x in tt])
    v = np.gradient(hs) * 60
    vn = np.clip(v / 9000.0, 0, 1) ** 0.6
    pan = np.clip((np.array([camera(x).proj(geometry()[0].at(head_s(x)))[0] for x in tt]) / cx.S - 540) / 540, -1, 1) * 0.6
    s.fx(0.0, ol.line_tone(DUR, lambda x: float(np.interp(x, tt, vn)), lambda x: float(np.interp(x, tt, pan)), grit=0.8), -14)
    s.fx(1.05, A.tick(0.05, seed=300), -14)
    # eight letters stand: latch + metal, rising pitch
    for i in range(len(WORD)):
        s.fx(t_up(i) + 0.03, A.tick(0.06, seed=310 + i), -12)
        s.fx(t_up(i) + 0.05, A.ping(0.4, f=880 * 2 ** (i / 12 * 2), seed=320 + i), -24)
    s.fx(t_up(0) - 0.1, A.whoosh(1.2, seed=330, pan_from=0.4, pan_to=-0.2), -12)        # the swoop down
    s.fx(t_up(7) + 0.35, A.sub_impact(1.0, seed=331), -9)                                  # the camera lands low
    # passing T, H, R at speed
    for i, tp in enumerate([2.35, 2.62, 2.92]):
        s.fx(tp - 0.15, A.whoosh(0.32, seed=340 + i, pan_from=-0.2, pan_to=-0.9), -16)
    s.eng(2.1, 632.6, 1.9, -16)
    s.fx(3.7, A.whoosh(0.6, seed=350, pan_from=-0.6, pan_to=0.6), -13)                     # the bank
    s.fx(4.45 - 0.5, A.reverse_impact(0.5, seed=351), -12)
    s.fx(4.45, A.crack(0.25, seed=352), -14)                                               # into the counter
    s.fx(4.68, A.sub_impact(1.2, seed=353), -5)                                            # out of the tunnel
    s.fx(4.68, A.ping(0.8, f=1568, seed=354), -20)
    s.eng(4.6, FINAL[2] + 4.6 * 0.7, DUR - 4.6, -13)
    return s.write(path)
