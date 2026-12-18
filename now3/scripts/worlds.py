"""the six worlds of V3, outermost first; the last is the first again."""
import numpy as np
import tunnel as T, core as C
def build():
    ca = T.anchor_track('causeway', 30, (990, 300))
    W0 = T.World('causeway', lambda n: float(np.clip(4 + n * 0.3, 0, 128.5)), ca, 0.40, tint=(1.0, 1.0, 1.0), far_band=(0.35, 0.7))
    W1 = T.World('rider', T.pingpong(2, 44, 0.22), T.anchor_track('rider', 15, (1750, 330)), 0.40, tint=(1.02, 1.0, 0.97))
    cs, ss = T.car_size('chase', 60), T.car_size('stadium', 70)
    W2 = T.World('chase', T.pingpong(10, 88, 0.3), T.car_anchor('chase'), ss and cs / ss * 0.9, mode='subject', rot=0.0, tint=(1.0, 1.0, 1.0))
    W3 = T.World('stadium', lambda n: float(np.clip(80 - max(0, n - 560) * 0.22, 2, 80)), T.anchor_track('stadium', 5, (990, 600)), 0.40,
                 tint=(0.98, 1.0, 1.02), subj=T.car_anchor('stadium'))
    W4 = T.World('spiral', T.pingpong(0, 24, 0.12), T.anchor_track('spiral', 5, (900, 555)), 0.40, tint=(1.03, 1.0, 0.96))
    W5 = T.World('causeway', lambda n: float(np.clip((n - 900) * 0.3, 0, 128.5)) if n > 900 else 0.0, ca, 0.40)
    W2.ref_t, W3.ref_t = 60.0, 75.0
    return [W0, W1, W2, W3, W4, W5]
