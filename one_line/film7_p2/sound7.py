"""Stage 7 / Iteration 2C: the re-timed mix.  (Iteration 2B's mix, stage5/one_line_mix.wav, was not re-timed to the
2B picture.)  Built procedurally, like Stage 5's sound.py, from the same song window, footage engine beds and
synthesised accents, keyed to the 2C picture events:

  * every event that happens in world time inside the TIME RELIEF ramp (12.30-13.70) is mapped to the reel by the
    inverse of cine7.warp, so the sound lands on the picture, not on the world clock;
  * the slowdown itself is heard: the music goes under (low-pass) while time is stretched, and comes back on the
    catch-up with a whoosh;
  * new layers: the ONE going back into its slot, the page folding up, the lateral truck, the staircase forming,
    the line walking the steps (STAIR) or aligning (FRAME), the six S7 cuts (drop, contact, lift), the release, the
    four pieces separating, the ink fills, the outro pen;
  * the 'pen' line tone keeps running through all four worlds, now sampled on the warped clock, and in S7 it is the
    blade: it sounds only while the blade moves (lift, travel, drop) and is silent in the stillnesses.

I cannot listen.  Everything here is designed and measured (loudness, true peak, onset alignment), not heard.
python3 film7/sound7.py OUT.wav"""
import sys, os
import numpy as np
import cx, ol
from ol import BEAT, seg
import tl
from tl import M0, DUR, DROP, SEAM_23, PORTAL, SEAM_45, SEAM_56, SEAM_67, LOCK
import cine7, v7

A = cx.A
EVENTS = []          # (reel t, label) for the timing map and the onset check


def b(k):
    return k * BEAT


# ------------------------------------------------------------------ clocks
_TT = np.arange(0.0, DUR + 0.5, 1 / 1000)
_WW = np.array([cine7.warp(x) for x in _TT])


def reel(tp):
    """Reel time at which world time tp is on screen (inverse of cine7.warp)."""
    return float(np.interp(tp, _WW, _TT))


def ev(s, t, x, db, label=None):
    s.fx(t, x, db)
    if label:
        EVENTS.append((round(float(t), 3), label))


# ------------------------------------------------------------------ designed sounds
def paper_fold(dur=1.1, seed=1):
    """A large sheet bending: a slow swell of band-limited noise with paper crackle grains, denser at the crease."""
    n = int(dur * A.SR)
    t = np.arange(n) / A.SR
    body = A._bp(A._noise(n, seed), 250, 2200) * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    rng = np.random.default_rng(seed)
    crk = np.zeros(n, np.float32)
    for _ in range(int(60 * dur)):
        k = int(rng.beta(2.2, 1.4) * (n - 400))
        g = rng.uniform(0.2, 1.0)
        crk[k:k + 120] += g * A._noise(120, int(rng.integers(1 << 30)), "white") * np.exp(-np.arange(120) / 25)
    crk = A._bp(crk, 1800, 7000)
    x = 0.55 * body / (np.abs(body).max() + 1e-9) + 0.6 * crk / (np.abs(crk).max() + 1e-9)
    return A.stereo(x.astype(np.float32), 0.15)


def slice_(dur=0.14, seed=2, pan=0.0):
    """A blade through paper: a bright, very fast noise burst with a falling band."""
    n = int(dur * A.SR)
    t = np.arange(n) / A.SR
    w = A._noise(n, seed, "white")
    hi = A._bp(w, 3500, 11000) * np.exp(-t / 0.018)
    mid = A._bp(w, 900, 3200) * np.exp(-t / 0.045)
    x = 0.9 * hi / (np.abs(hi).max() + 1e-9) + 0.45 * mid / (np.abs(mid).max() + 1e-9)
    x[:24] *= np.linspace(0, 1, 24)
    return A.stereo(x.astype(np.float32), pan)


def fall(dur=0.8, seed=3, pan=0.0):
    """Off-cuts falling away: soft low air, receding."""
    n = int(dur * A.SR)
    t = np.arange(n) / A.SR
    x = A._lp(A._noise(n, seed), 900) * np.exp(-t / (dur * 0.35)) * np.clip(t / 0.03, 0, 1)
    return A.stereo((x / (np.abs(x).max() + 1e-9)).astype(np.float32), pan)


# ------------------------------------------------------------------ the pen (the line tone's drive)
def _head_screen(tp):
    if tp < PORTAL:
        import paper
        g = paper.geometry()
        return paper.camera(tp).proj(g["lp"].at(paper.head_s(tp))) / cx.S
    if tp < SEAM_45:
        import paper, corridor as co
        g = paper.geometry()
        return co.camera(tp).proj(g["lp"].at(paper.head_s(tp))) / cx.S
    import typeworld as tw
    tq = min(tp, SEAM_67 - 1e-3)
    lp = tw.geometry(tq)[0]
    return tw.camera(tq).proj(lp.at(tw.head_s(tq))) / cx.S


def line_drive():
    tt = np.arange(0, SEAM_67, 1 / 120)
    pos = np.array([_head_screen(cine7.warp(x)) for x in tt], float)
    pos[:, 0] = np.clip(pos[:, 0], -400, 1480)
    pos[:, 1] = np.clip(pos[:, 1], -400, 2320)
    v = np.linalg.norm(np.gradient(pos, axis=0), axis=1) * 120
    v = np.where(tt < b(1), 0, v)
    v[(tt > PORTAL - 0.30) & (tt < PORTAL)] = 0
    for sc in (PORTAL, SEAM_45):
        v[np.abs(tt - sc) < 0.03] = 0
    v = np.convolve(v, np.ones(9) / 9, "same")
    vn = np.clip(v / 4000.0, 0, 1) ** 0.6
    pan = np.clip((pos[:, 0] - 540) / 540, -1, 1) * 0.6
    # S7-S8 on the delta clock
    import mark, forge7, outro7
    t2 = np.arange(SEAM_67, DUR, 1 / 120)
    d = t2 - SEAM_67 + BEAT
    if forge7.mode() == "CUT6":
        import cut7
        st = [cut7.blade(x) for x in d]
        an = np.array([q[1] for q in st]); th = np.array([q[0] for q in st]); lf = np.array([q[2] for q in st])
        sp = (np.linalg.norm(np.gradient(an, axis=0), axis=1) + 600 * np.abs(np.gradient(th)) + np.abs(np.gradient(lf))) * 120
        v2 = np.clip(sp / 2600.0, 0, 1) ** 0.6 * (d < cut7.REL() + 0.02)
        v2 += np.array([0.8 * seg(x, 3.30, 3.40) * (1 - seg(x, 3.56, 3.66)) for x in d])          # the contraction
    else:
        v2 = np.array([seg(x, *mark.T_GROW) * (1 - seg(x, mark.T_SWEEP[1] - 0.25, mark.T_SWEEP[1])) for x in d])
        v2 += np.array([seg(x, 3.36, 3.45) * (1 - seg(x, mark.LOCK - 0.05, mark.LOCK)) for x in d]) * 0.8
    v2 += np.array([0.35 * seg(x, mark.LOCK + 0.55, mark.LOCK + 0.62) * (1 - seg(x, mark.LOCK + 1.15, mark.LOCK + 1.25))
                    for x in d])
    p2 = np.zeros_like(t2)
    om = outro7.mode()
    if om == "A":                                       # the plate stroke, then the exit
        v2 += np.array([0.30 * seg(x, outro7.T_PEN[0], outro7.T_PEN[0] + 0.08) * (1 - seg(x, outro7.T_PEN[1] - 0.1, outro7.T_PEN[1]))
                        for x in d])
    if om in ("A", "R"):                                # the exit: the pen accelerates out to the right
        e0, e1 = (outro7.T_EXIT if om == "A" else (outro7.END - 1.05, outro7.END - 0.20))
        ex = np.array([seg(x, e0, e1) for x in d])
        v2 += 0.75 * ex ** 2 * (d < e1 + 0.02)
        p2 = 0.8 * ex
    T = np.concatenate([tt, t2]); V = np.concatenate([vn, v2]); P = np.concatenate([pan, p2])
    return T, V, P


# ------------------------------------------------------------------ the mix
def build(path):
    EVENTS.clear()
    s = cx.Sound(DUR, M0)
    # ---------------------------------------------------------------- S1 THE PAGE
    for i in range(13):
        s.fx(0.05 + i * 0.03, A.tick(0.03, seed=100 + i), -24)
    ev(s, b(1), A.tick(0.08, seed=120), -10, "S1 head lands")
    s.fx(b(1), A.ping(0.5, f=1760, seed=121), -22)
    s.eng(b(1), 665.30, b(6) - b(1) + 0.6, -12, speed=1.18)
    for k in (2, 3, 4, 5):
        s.fx(b(k), A.tick(0.06, seed=130 + k), -13)
    s.fx(b(6) + 0.2, A.tick(0.07, seed=140), -9)
    s.fx(b(6) + 0.2, A.ping(0.6, f=2637, seed=141), -17)
    s.fx(b(7) - 0.5, A.riser(DROP - b(7) + 0.5, seed=150), -11)
    s.fx(DROP - 0.45, A.reverse_impact(0.45, seed=151), -12)
    # ---------------------------------------------------------------- S2 THE FOLD (2C)
    ev(s, DROP, A.sub_impact(1.5, seed=152), -4, "DROP")
    s.fx(DROP - 0.05, A.whoosh(0.7, seed=153, pan_from=0.0, pan_to=0.0), -9)
    import page7
    for j in range(3):                                   # E, N, O drop back into the slot
        ev(s, page7.ONE_OUT + 0.36 + 0.07 * j, A.tick(0.04, seed=155 + j), -19, f"ONE {'ENO'[j]} into slot")
    ev(s, 5.40, paper_fold(1.25, seed=156), -12, "page begins to fold up")
    import sky7
    tq = np.arange(5.5, 7.5, 1 / 200)
    th = np.array([sky7.fold_theta(x) for x in tq])
    t_up = float(tq[np.argmax(th >= 86.0)])
    ev(s, t_up - 0.02, A.tick(0.07, seed=157), -16, "the wall stands (crease settles)")
    s.fx(t_up, A.sub_impact(0.9, f0=70, f1=30, seed=158), -16)
    s.fx(5.20, A.whoosh(1.25, seed=159, pan_from=-0.5, pan_to=0.5), -19)             # the lateral truck: the foreground slides L -> R
    ev(s, 6.72 - 0.30, A.whoosh(0.55, seed=161, pan_from=0.0, pan_to=0.0), -12, "dive on the beat 6.72 (whoosh peak)")
    import paper
    for i, tu in enumerate(paper.fig_times()):
        s.fx(tu + 0.05, A.tick(0.05, seed=160 + i), -14)
        s.fx(tu + 0.05, A.ping(0.35, f=1975 + 140 * i, seed=170 + i), -26)
    tt = np.arange(DROP, PORTAL, 1 / 60)
    zz = np.array([paper.cam_z(x) if x >= 5.4 else 0.0 for x in tt])
    for i, (side, zb, w, clip) in enumerate(paper.FIGS):
        k = int(np.argmax(zz >= zb))
        if k > 0:
            s.fx(float(tt[k]) - 0.18, A.whoosh(0.36, seed=180 + i, pan_from=0.2 * side, pan_to=0.9 * side), -19)
    s.eng(DROP + 0.05, 667.0, SEAM_23 - DROP + 0.3, -15, speed=1.1)
    # ---------------------------------------------------------------- S3 THE VISOR
    P = PORTAL
    s.eng(SEAM_23, 720.9, 1.3, -13)
    s.eng(SEAM_23 + 1.25, 722.15, P - 0.30 - SEAM_23 - 1.25, -15, speed=0.62)
    s.fx(SEAM_23 + 0.95, A.tick(0.06, seed=210), -16)
    s.fx(SEAM_23 + 0.98, A.ping(0.45, f=2349, seed=211), -24)
    s.fx(P - 1.05, A.riser(0.75, seed=212), -10)
    s.fx(P - 0.26, A.whoosh(0.28, seed=214, pan_from=0.0, pan_to=0.0), -19)
    # ---------------------------------------------------------------- S4 THE CORRIDOR
    ev(s, P, A.sub_impact(1.6, seed=215), -3, "PORTAL")
    s.fx(P, A.crack(0.3, seed=216), -14)
    s.fx(P + 0.01, A.ping(0.9, f=1319, seed=217), -20)
    s.eng(P, 112.6, cine7.R0 - P + 0.25, -16)
    import corridor as co
    ts = np.linspace(P, SEAM_45, 400)
    sc = np.array([co.cam_s(x) for x in ts])
    for i, (pl, w, clip, smid, side) in enumerate(co.walls()):
        if side > 0 and i % 4 == 1:
            continue
        k = int(np.argmax(sc >= smid))
        if k == 0:
            continue
        s.fx(reel(float(ts[k]) - 0.16), A.whoosh(0.34, seed=230 + i, pan_from=0.25 * side, pan_to=0.95 * side), -21)
    t_split = co.T_CLIMB[1]
    ev(s, reel(t_split) - 0.02, A.tick(0.07, seed=260), -10, "line reaches the window top")
    s.fx(reel(t_split), A.ping(0.7, f=2637, seed=261), -18)
    s.fx(reel(t_split) - 0.55, A.riser(0.8, seed=262), -20)
    # ---------------------------------------------------------------- TIME RELIEF (2C)
    import crest7
    for i in range(7):                                   # each slat steps back into its own moment
        t0 = crest7.T0 + (0.10 + 0.03 * i if crest7.relief() != "ARC" else 0.18 + 0.045 * i)
        ev(s, reel(t0) + 0.03, A.tick(0.05, seed=270 + i), -17 - i * 0.6, f"slat {i} steps back")
        s.fx(reel(t0) + 0.03, A.ping(0.35, f=1760 * 2 ** (-2 * i / 12), seed=280 + i), -27)
    s.fx(reel(12.62) - 0.05, A.sub_impact(1.3, f0=60, f1=26, seed=290), -14)     # time thickens
    ev(s, cine7.FAST_C - 0.22, A.whoosh(0.5, seed=291, pan_from=-0.3, pan_to=0.3), -11, "catch-up (time snaps back)")
    import typeworld as tw
    rel = crest7.relief()
    if rel in ("STAIR", "FRAME"):                        # the line meets each depth transition
        tq = np.arange(SEAM_45, 13.6, 1 / 400)
        hs = np.array([tw.head_s(x) for x in tq])
        lp, s_climb, s_ul = tw.geometry(13.6)
        pts = lp.pts
        # corners = where the path turns by more than 45 degrees, between the climb's top and the underline
        dv = np.diff(pts, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True) + 1e-9
        turn = np.arccos(np.clip((dv[1:] * dv[:-1]).sum(1), -1, 1))
        idx = np.where(turn > 0.10)[0] + 1
        cs = lp.s[idx]
        cs = cs[(cs > s_climb - 50) & (cs < s_ul)]
        groups = []
        for c in cs:
            if not groups or c - groups[-1] > 60:
                groups.append(c)
        for k, c in enumerate(groups[:16]):
            j = int(np.argmax(hs >= c))
            if j == 0:
                continue
            tr = reel(float(tq[j]))
            ev(s, tr, A.tick(0.03, seed=500 + k), -18, f"line turns corner {k}")
            s.fx(tr, A.ping(0.25, f=2349 * 2 ** (-k / 12), seed=520 + k), -29)
        if rel == "FRAME":
            ev(s, reel(crest7.TSTAR), A.ping(1.2, f=1976, seed=540), -15, "time layers align")
    # ---------------------------------------------------------------- S5 THE WORD
    s.fx(reel(SEAM_45 - 0.04), A.whoosh(0.6, seed=300, pan_from=0.0, pan_to=0.0), -12)
    s.fx(13.95, A.tick(0.05, seed=301), -14)
    for i, tu in enumerate(tw.T_UP):
        s.fx(tu + 0.03, A.tick(0.06, seed=310 + i), -12)
        s.fx(tu + 0.05, A.ping(0.4, f=880 * 2 ** (i / 12 * 2), seed=320 + i), -24)
    s.fx(tw.T_UP[0] - 0.1, A.whoosh(1.2, seed=330, pan_from=0.4, pan_to=-0.2), -12)
    s.fx(15.15, A.sub_impact(1.0, seed=331), -10)
    for i, tp in enumerate([15.42, 15.69, 15.99]):
        s.fx(tp - 0.15, A.whoosh(0.32, seed=340 + i, pan_from=-0.2, pan_to=-0.9), -16)
    s.eng(15.17, 632.6, 1.9, -16)
    # ---------------------------------------------------------------- S6 THE COUNTER
    s.fx(16.55, A.whoosh(0.6, seed=350, pan_from=-0.6, pan_to=0.6), -13)
    s.fx(17.40 - 0.5, A.reverse_impact(0.5, seed=351), -12)
    ev(s, 17.40, A.crack(0.25, seed=352), -14, "into the counter")
    s.fx(17.62, A.sub_impact(1.2, seed=353), -6)
    s.fx(17.62, A.ping(0.8, f=1568, seed=354), -20)
    s.eng(17.55, tw.final_st(17.55), 1.5, -13)
    # ---------------------------------------------------------------- S7 THE CUT (2C: six cuts)
    import mark, forge7
    o = SEAM_67 - BEAT
    s.fx(o + mark.T_PIV[0], A.tick(0.07, seed=400), -9)
    s.fx(o + mark.T_PIV[0] + 0.02, A.ping(0.6, f=2093, seed=401), -18)
    if forge7.mode() == "CUT6":
        import cut7
        from exp_d import SHARDS
        cl = cut7.cuts()
        R = cut7.REL()
        fpitch = [1568, 1760, 1976, 2093, 2349, 1175]
        for i, (kind, v, nm, tc) in enumerate(cl):
            t = o + tc
            pan = 0.0 if kind == "h" else float(np.clip((v - 900) / 500, -0.7, 0.7))
            if i > 0:
                s.fx(t - 0.10, A.reverse_impact(0.10, seed=600 + i), -18)                # the blade drops
            ev(s, t, slice_(0.14, seed=610 + i, pan=pan), -8 if i < 5 else -5, f"cut {i + 1} {nm}")
            s.fx(t, A.crack(0.12 if i < 5 else 0.3, seed=620 + i), -18 if i < 5 else -11)
            s.fx(t + 0.005, A.ping(0.45 if i < 5 else 1.4, f=fpitch[i], seed=630 + i, pan=pan), -24 if i < 5 else -16)
            if i < 5:                                                                   # the lift, off the surface
                nxt = cl[i + 1][3]
                gap = nxt - tc
                s.fx(t + min(0.10, 0.30 * gap), A.whoosh(0.14, seed=640 + i, pan_from=pan, pan_to=-pan * 0.5), -26)
        ev(s, o + R, A.sub_impact(1.4, f0=80, f1=30, seed=650), -7, "RELEASE (spine)")
        s.fx(o + R + 0.06, fall(0.9, seed=651, pan=-0.2), -16)                          # the off-cuts fall away
        s.fx(o + R + 0.12, fall(0.8, seed=652, pan=0.35), -19)
        pans = {"A": -0.5, "B": -0.1, "C": 0.1, "D": 0.5}
        for i, kk in enumerate("BDCA"):                                                 # the pieces separate in depth
            t = o + R + 0.08 + 0.06 * i
            ev(s, t, A.shutter(seed=660 + i), -15, f"piece {kk} separates")
            s.fx(t, A.whoosh(0.30, seed=670 + i, pan_from=pans[kk] * 0.3, pan_to=pans[kk]), -21)
        s.fx(o + R + 0.10, A.whoosh(1.0, seed=420, pan_from=-0.6, pan_to=0.7), -15)       # the orbit
        for i in range(4):
            t = o + 2.90 + i * 0.12
            ev(s, t, A.tick(0.06, seed=440 + i), -12, f"ink fill {'BDCA'[i]}")
            s.fx(t, A.ping(0.3, f=1175 * (1 + i * 0.12), seed=450 + i), -25)
        s.fx(o + 3.30, A.whoosh(0.30, seed=680, pan_from=0.0, pan_to=0.0), -18)           # the spine contracts
    else:
        s.fx(o + mark.T_SWEEP[0] - 0.02, A.whoosh(0.55, seed=402, pan_from=0.0, pan_to=0.0), -13)
        for i, (k, c, tb) in enumerate(sorted(mark.copies(), key=lambda r: r[2])):
            s.fx(o + tb, A.tick(0.04, seed=410 + i), -17)
        s.fx(o + mark.T_ORB[0], A.whoosh(1.0, seed=420, pan_from=-0.6, pan_to=0.7), -13)
        for k in "ABCD":
            s.fx(o + mark.FLASH[k] * BEAT / 2, A.shutter(seed=430 + ord(k)), -15)
        for i in range(4):
            s.fx(o + 2.95 + i * BEAT / 4, A.tick(0.06, seed=440 + i), -12)
    s.fx(LOCK - 1.4, A.riser(1.4, seed=460), -13)
    s.fx(LOCK - 0.5, A.reverse_impact(0.5, seed=461), -10)
    # ---------------------------------------------------------------- S8 THE LOCK + the one-stroke slate
    ev(s, LOCK, A.sub_impact(2.6, seed=462), -2, "LOCK")
    s.fx(LOCK, A.crack(0.3, seed=463), -12)
    s.fx(LOCK + 0.01, A.ping(2.6, f=1760, seed=464), -16)
    s.fx(LOCK + 1.05, A.tick(0.05, seed=465), -18)
    n = int((DUR - LOCK) * A.SR)                         # the stillness has air: a faint room tone, never dead silence
    rt = A._lp(A._bp(A._noise(n, 466), 120, 3000), 1800)
    rt = rt / (np.abs(rt).max() + 1e-9) * np.clip(np.arange(n) / (0.6 * A.SR), 0, 1)
    s.fx(LOCK + 0.05, A.stereo(rt.astype(np.float32), 0.0), -26)
    import outro7
    dl = SEAM_67 - BEAT
    if outro7.mode() == "A":
        P_ = outro7._pen_path(*mark.logo()[3:5])
        L_ = outro7._cum(P_)
        for k in (1, 2, 3, 4):                                   # the pen turns each corner of the plate
            u = L_[k] / L_[5]
            # invert the eased pen clock numerically
            uu = np.linspace(0, 1, 2001)
            ee = np.array([ol.ease_io(x, 2) for x in uu])
            tc = outro7.T_PEN[0] + (outro7.T_PEN[1] - outro7.T_PEN[0]) * float(np.interp(u, ee, uu))
            ev(s, dl + tc, A.tick(0.03, seed=700 + k), -20, f"pen corner {k}")
        s.fx(dl + outro7.T_PEN[1], A.tick(0.06, seed=705), -16)
    if outro7.mode() in ("A", "R"):
        e1 = outro7.T_EXIT[1] if outro7.mode() == "A" else outro7.END - 0.20
        ev(s, dl + e1, A.tick(0.03, seed=710), -17, "the line leaves frame")
    # ---------------------------------------------------------------- the line, audible across all four worlds
    T, V, Pn = line_drive()
    s.fx(0.0, ol.line_tone(DUR, lambda x: float(np.interp(x, T, V)), lambda x: float(np.interp(x, T, Pn)), grit=0.65), -15)

    def env(x):
        g = np.ones_like(x)
        g[(x > P - 0.30) & (x < P)] = 0.0
        g *= np.clip(1 - (x - LOCK) / 0.012, 0, 1)
        return g

    r0, r1 = reel(12.62), cine7.FAST_C - 0.05

    def prep(m):                                         # the music goes under while time is stretched
        m.lowpass_window("music", r0, r1, f=650, xf=0.12)
    return s.write(path, music_env=env, prep=prep)


if __name__ == "__main__":
    out = sys.argv[1]
    i, tp = build(out)
    print(f"{out}: integrated {i:.2f} LUFS, true peak {tp:.2f} dBTP")
    import json
    with open(os.path.splitext(out)[0] + "_events.json", "w") as f:
        json.dump(sorted(EVENTS), f, indent=1)
