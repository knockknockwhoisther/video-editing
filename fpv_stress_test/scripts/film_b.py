"""ZINDAGI — section B: the release on ONE and hook phrase 1 ("the partner").
A shot list of re-timed clips; each clip = (film_start, film_end, src_start, speed keys, options)."""
import numpy as np, cv2, math, functools
import zcore as Z
from zcore import px, fr
import film_a as A

F_DROP = A.F_DROP                     # 231
def B(k): return fr(Z.beat(k))         # film frame of beat k after drop

class Clip:
    def __init__(self, f0, f1, s0, keys, sat=0.86, exposure=0.0, fx=None, zoom=None):
        self.f0, self.f1 = f0, f1
        self.ramp = Z.Ramp(s0, keys, f1 - f0 + 1)
        self.sat, self.exp, self.fx, self.zoom = sat, exposure, fx, zoom
    def src_range(self):
        return self.ramp.pos[0], self.ramp.pos[-2]
    def render(self, n):
        loc = n - self.f0; pos, sp = self.ramp.at(loc)
        img = Z.grade(Z.retimed(pos, sp), sat=self.sat, exposure=self.exp)
        if self.zoom:
            z, cx, cy = self.zoom(loc)
            img = Z.affine(img, z, 0, cx, cy)
        if self.fx: img = self.fx(img, loc, n)
        return img

def release_fx(img, loc, n):
    """ONE: the held frame bursts. Radial zoom-blur decays over 6 frames; the forward path stretches away."""
    if loc < 6:
        k = (1 - loc / 6) ** 2
        acc = img.copy(); N = 6
        for j in range(1, N):
            acc += Z.affine(img, 1 + 0.035 * k * j, 0, *A.P(1991, 829))
        img = acc / N
        L = Z.Layer(); c = np.array(A.P(1991, 829))
        for j in range(3):
            off = np.array(A.P(380, 420)) * (1 + loc * 0.9 + j * 0.25)
            L.polyline([c + off * 0.2, c + off], Z.VERM, 4, (1 - loc / 6) * (1 - j * 0.3), dash=(26, 16))
        img = Z.over(img, L.rgba)
    return img

def punch(loc):     # scale punch on the release, 1.10 -> 1.0
    return 1.0 + 0.10 * (1 - Z.ease(loc / 9)), *A.P(1991, 829)

CLIPS = [
    Clip(F_DROP, B(2), 64, [(0, 2.2), (8, 0.7), (40, 0.62)], fx=release_fx, zoom=punch),         # S01 partner orbit
    Clip(B(2), B(4), 90, [(0, 1.0), (10, 2.6), (18, 1.0), (40, 0.9)]),                           # S02 chicane + whip
    Clip(B(4), B(5), 218, [(0, 1.0), (20, 1.0)]),                                                # S05 hairpin dive
    Clip(B(5), B(6), 264, [(0, 1.0), (20, 1.0)], exposure=0.3),                                  # S07 garage chase
    Clip(B(6), B(8), 278, [(0, 1.0), (14, 1.25), (40, 1.35)], exposure=0.25),                     # S07 → sun flare exit
]

def frame(n):
    for c in CLIPS:
        if c.f0 <= n < c.f1:
            return Z.finish(c.render(n), n)
    raise ValueError(n)

if __name__ == '__main__':
    for c in CLIPS: print(c.f0, c.f1, [round(x, 1) for x in c.src_range()])
