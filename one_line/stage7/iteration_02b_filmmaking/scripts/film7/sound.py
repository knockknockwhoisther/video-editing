"""The film's one 25-second mix: the song from M0 (reel 0 = song 6.862), cut on LOCK; a 0.3 s hole before the portal;
engine beds from the footage; the designed accents of experiments A-D re-timed onto the film's clock; and one
continuous 'pen' tone driven by the line's head speed on screen across all four worlds."""
import numpy as np
import cx, ol
from ol import BEAT, seg
import tl
from tl import M0, DUR, DROP, SEAM_23, PORTAL, SEAM_45, SEAM_56, SEAM_67, LOCK

A = cx.A


def b(k):
    return k * BEAT


def _head_screen(t):
    """Screen position (design units) of the line's head, in whichever world the film is in at t."""
    if t < PORTAL:
        import paper
        g = paper.geometry()
        return paper.camera(t).proj(g["lp"].at(paper.head_s(t))) / cx.S
    if t < SEAM_45:
        import paper, corridor as co
        g = paper.geometry()
        return co.camera(t).proj(g["lp"].at(paper.head_s(t))) / cx.S
    import typeworld as tw
    lp = tw.geometry()[0]
    return tw.camera(min(t, SEAM_67 - 1e-3)).proj(lp.at(tw.head_s(min(t, SEAM_67 - 1e-3)))) / cx.S


def line_drive():
    tt = np.arange(0, SEAM_67, 1 / 120)
    pos = np.array([_head_screen(x) for x in tt], float)
    pos[:, 0] = np.clip(pos[:, 0], -400, 1480)
    pos[:, 1] = np.clip(pos[:, 1], -400, 2320)
    v = np.linalg.norm(np.gradient(pos, axis=0), axis=1) * 120
    v = np.where(tt < b(1), 0, v)
    v[(tt > PORTAL - 0.30) & (tt < PORTAL)] = 0                                       # the hole before the portal
    for sc in (PORTAL, SEAM_45):                     # world changes: the derivative is meaningless across the seam
        v[np.abs(tt - sc) < 0.03] = 0
    v = np.convolve(v, np.ones(9) / 9, "same")
    vn = np.clip(v / 4000.0, 0, 1) ** 0.6
    pan = np.clip((pos[:, 0] - 540) / 540, -1, 1) * 0.6
    # D (S7-S8): the sweep, the convergence, the widening hairline (delta clock)
    import mark
    t2 = np.arange(SEAM_67, DUR, 1 / 120)
    d = t2 - SEAM_67 + BEAT
    v2 = np.array([seg(x, *mark.T_GROW) * (1 - seg(x, mark.T_SWEEP[1] - 0.25, mark.T_SWEEP[1])) for x in d])
    v2 += np.array([seg(x, 3.36, 3.45) * (1 - seg(x, mark.LOCK - 0.05, mark.LOCK)) for x in d]) * 0.8
    v2 += np.array([0.35 * seg(x, mark.LOCK + 0.55, mark.LOCK + 0.62) * (1 - seg(x, mark.LOCK + 1.15, mark.LOCK + 1.25)) for x in d])
    T = np.concatenate([tt, t2]); V = np.concatenate([vn, v2]); P = np.concatenate([pan, np.zeros_like(t2)])
    return T, V, P


def build(path):
    s = cx.Sound(DUR, M0)
    # ---------------------------------------------------------------- S1 THE PAGE (experiment A's clock = the film's)
    for i in range(13):
        s.fx(0.05 + i * 0.03, A.tick(0.03, seed=100 + i), -24)
    s.fx(b(1), A.tick(0.08, seed=120), -10)
    s.fx(b(1), A.ping(0.5, f=1760, seed=121), -22)
    s.eng(b(1), 665.30, b(6) - b(1) + 0.6, -12, speed=1.18)
    for k in (2, 3, 4, 5):
        s.fx(b(k), A.tick(0.06, seed=130 + k), -13)
    s.fx(b(6) + 0.2, A.tick(0.07, seed=140), -9)
    s.fx(b(6) + 0.2, A.ping(0.6, f=2637, seed=141), -17)
    s.fx(b(7) - 0.5, A.riser(DROP - b(7) + 0.5, seed=150), -11)
    s.fx(DROP - 0.45, A.reverse_impact(0.45, seed=151), -12)
    # ---------------------------------------------------------------- S2 THE FLOOR
    s.fx(DROP, A.sub_impact(1.5, seed=152), -4)
    s.fx(DROP - 0.05, A.whoosh(0.7, seed=153, pan_from=0.0, pan_to=0.0), -9)        # LINE falls, the page tips
    import paper
    for i, tu in enumerate(paper.fig_times()):                                      # each figure stands: latch + metal
        s.fx(tu + 0.05, A.tick(0.05, seed=160 + i), -14)
        s.fx(tu + 0.05, A.ping(0.35, f=1975 + 140 * i, seed=170 + i), -26)
    tt = np.arange(DROP, PORTAL, 1 / 60)
    zz = np.array([paper.cam_z(x) if x >= 5.4 else 0.0 for x in tt])
    for i, (side, zb, w, clip) in enumerate(paper.FIGS):                            # ... and passes: doppler, its side
        k = int(np.argmax(zz >= zb))
        if k > 0:
            s.fx(float(tt[k]) - 0.18, A.whoosh(0.36, seed=180 + i, pan_from=0.2 * side, pan_to=0.9 * side), -19)
    s.eng(DROP + 0.05, 667.0, SEAM_23 - DROP + 0.3, -15, speed=1.1)
    # ---------------------------------------------------------------- S3 THE VISOR (experiment B, tau = t - SEAM_23)
    P = PORTAL
    s.eng(SEAM_23, 720.9, 1.3, -13)
    s.eng(SEAM_23 + 1.25, 722.15, P - 0.30 - SEAM_23 - 1.25, -15, speed=0.62)       # the slow motion, pitched down
    s.fx(SEAM_23 + 0.95, A.tick(0.06, seed=210), -16)
    s.fx(SEAM_23 + 0.98, A.ping(0.45, f=2349, seed=211), -24)
    s.fx(P - 1.05, A.riser(0.75, seed=212), -10)                                      # ... and everything stops:
    s.fx(P - 0.26, A.whoosh(0.28, seed=214, pan_from=0.0, pan_to=0.0), -19)          # 300 ms of near silence,
                                                                                      # a faint suction into the hole
    # ---------------------------------------------------------------- S4 THE CORRIDOR
    s.fx(P, A.sub_impact(1.6, seed=215), -3)
    s.fx(P, A.crack(0.3, seed=216), -14)
    s.fx(P + 0.01, A.ping(0.9, f=1319, seed=217), -20)
    s.eng(P, 112.6, SEAM_45 - P + 0.25, -16)
    import corridor as co
    ts = np.linspace(P, SEAM_45, 400)
    sc = np.array([co.cam_s(x) for x in ts])
    for i, (pl, w, clip, smid, side) in enumerate(co.walls()):
        if side > 0 and i % 4 == 1:
            continue
        k = int(np.argmax(sc >= smid))
        if k == 0:
            continue
        s.fx(float(ts[k]) - 0.16, A.whoosh(0.34, seed=230 + i, pan_from=0.25 * side, pan_to=0.95 * side), -21)
    t_split = co.T_CLIMB[1]                                                          # the line splits the window
    s.fx(t_split - 0.02, A.tick(0.07, seed=260), -10)
    s.fx(t_split, A.ping(0.7, f=2637, seed=261), -18)
    s.fx(t_split - 0.55, A.riser(0.8, seed=262), -20)
    # ---------------------------------------------------------------- S5 THE WORD (experiment C, local + 13.071)
    s.fx(SEAM_45 - 0.04, A.whoosh(0.6, seed=300, pan_from=0.0, pan_to=0.0), -12)    # over the crest
    s.fx(13.95, A.tick(0.05, seed=301), -14)                                         # the underline lands
    import typeworld as tw
    for i, tu in enumerate(tw.T_UP):
        s.fx(tu + 0.03, A.tick(0.06, seed=310 + i), -12)
        s.fx(tu + 0.05, A.ping(0.4, f=880 * 2 ** (i / 12 * 2), seed=320 + i), -24)
    s.fx(tw.T_UP[0] - 0.1, A.whoosh(1.2, seed=330, pan_from=0.4, pan_to=-0.2), -12)  # the swoop down
    s.fx(15.15, A.sub_impact(1.0, seed=331), -10)                                     # the camera lands low
    for i, tp in enumerate([15.42, 15.69, 15.99]):                                    # passing T, H, R
        s.fx(tp - 0.15, A.whoosh(0.32, seed=340 + i, pan_from=-0.2, pan_to=-0.9), -16)
    s.eng(15.17, 632.6, 1.9, -16)
    # ---------------------------------------------------------------- S6 THE COUNTER
    s.fx(16.55, A.whoosh(0.6, seed=350, pan_from=-0.6, pan_to=0.6), -13)              # the bank
    s.fx(17.40 - 0.5, A.reverse_impact(0.5, seed=351), -12)
    s.fx(17.40, A.crack(0.25, seed=352), -14)                                         # into the counter
    s.fx(17.62, A.sub_impact(1.2, seed=353), -6)                                      # out of the tunnel
    s.fx(17.62, A.ping(0.8, f=1568, seed=354), -20)
    s.eng(17.55, tw.final_st(17.55), 1.5, -13)
    # ---------------------------------------------------------------- S7 THE MARK (experiment D, delta = t - 18.315)
    import mark
    o = SEAM_67 - BEAT
    s.fx(o + mark.T_PIV[0], A.tick(0.07, seed=400), -9)
    s.fx(o + mark.T_PIV[0] + 0.02, A.ping(0.6, f=2093, seed=401), -18)
    s.fx(o + mark.T_SWEEP[0] - 0.02, A.whoosh(0.55, seed=402, pan_from=0.0, pan_to=0.0), -13)
    for i, (k, c, tb) in enumerate(sorted(mark.copies(), key=lambda r: r[2])):
        s.fx(o + tb, A.tick(0.04, seed=410 + i), -17)
    s.fx(o + mark.T_ORB[0], A.whoosh(1.0, seed=420, pan_from=-0.6, pan_to=0.7), -13)
    s.fx(o + 2.1, A.whoosh(0.8, seed=421, pan_from=0.7, pan_to=-0.4), -15)
    for k in "ABCD":
        s.fx(o + mark.FLASH[k] * BEAT / 2, A.shutter(seed=430 + ord(k)), -15)
    for i in range(4):
        s.fx(o + 2.95 + i * BEAT / 4, A.tick(0.06, seed=440 + i), -12)
        s.fx(o + 2.95 + i * BEAT / 4, A.ping(0.3, f=1175 * (1 + i * 0.12), seed=450 + i), -25)
    s.fx(LOCK - 1.4, A.riser(1.4, seed=460), -11)
    s.fx(LOCK - 0.5, A.reverse_impact(0.5, seed=461), -10)
    # ---------------------------------------------------------------- S8 THE LOCK
    s.fx(LOCK, A.sub_impact(2.6, seed=462), -2)
    s.fx(LOCK, A.crack(0.3, seed=463), -12)
    s.fx(LOCK + 0.01, A.ping(2.6, f=1760, seed=464), -16)
    s.fx(LOCK + 1.05, A.tick(0.05, seed=465), -18)
    # ---------------------------------------------------------------- the line, audible across all four worlds
    T, V, Pn = line_drive()
    s.fx(0.0, ol.line_tone(DUR, lambda x: float(np.interp(x, T, V)), lambda x: float(np.interp(x, T, Pn)), grit=0.65), -15)

    def env(x):
        g = np.ones_like(x)
        g[(x > P - 0.30) & (x < P)] = 0.0                                             # the hole before the portal
        g *= np.clip(1 - (x - LOCK) / 0.012, 0, 1)                                    # the music cut
        return g
    return s.write(path, music_env=env)
