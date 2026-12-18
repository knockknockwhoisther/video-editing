"""SEQUENCE E (film 1127-1335, resolving to 1480): THE IMPOSSIBLE REVEAL. One continuous event.
1127-1215  the car's whole history (A) rises again, now out of the carved word (D), while the camera climbs.
1215       time stops. The rendered world is cut into 8,160 cards, each placed at its true 3D position (from the
           depth buffer) and carrying its piece of the frozen moment (C). The camera moves: parallax shows that
           the world has become fragments.
1283-1335  in the silence every fragment flies to an anamorphic position: from one viewpoint only, the cloud lines up
           into the film's first frame (B). Cards are colour-matched to their destination, so the opening image is
           first assembled out of pieces of the world, then resolves exactly on the downbeat (1335 = 146.31 s).
1335-      the causeway continues in the present."""
import numpy as np, cv2, math, functools
import core as C, look as L, r3, frag, seqA as A, seqD as D, seqB as Bq
N0, NFREEZE, NBRK, NHIT, NEND = 1127, 1215, 1283, 1335, 1480
CD = frag.Cards(16)
def present(n): return min(91.5, D.present(D.N0 + (D.N1 - D.N0)) + (n - N0) * 0.3)
def ribbon_pts(p, grow):
    R = A.ribbon(); age = p - R['kf']; vis = age >= 0; a = age[vis]; v = R['v'][vis]
    th = a * 0.11; h = A.lift(a, 1200) * 0.42 * grow
    x = R['gx'][vis] + R['nx'][vis] * v * (np.cos(th) - 1); y = R['gy'][vis] + R['ny'][vis] * v * (np.cos(th) - 1); z = -(h + v * np.sin(th) * grow)
    return np.stack([x, y, z], 1).astype(np.float32), R['col'][vis]
def camera(n):
    hero = D.camera(D.N1); O, ex, ey = D.frame_axes(); a = D.word(); cu, cv = a.shape[1] / 2, a.shape[0] / 2
    k1 = (D.W_(cu - 260, cv + 760, -260), D.W_(cu + 260, cv - 300, -420), 880.0, (0, 0, -1.0))
    if n <= NFREEZE:
        x = C.ease5((n - N0) / (NFREEZE - N0)); return C.lerp(hero[0], k1[0], x), C.lerp(hero[1], k1[1], x), C.lerp(hero[2], k1[2], x), (0, 0, -1.0)
    # through the frozen moment: drift sideways (parallax), then return to the viewpoint where it all lines up
    side = (k1[0] + D.W_(0, 0, 0) * 0 + np.r_[ex * 700 - ey * 500, 300], k1[1] + np.r_[ex * 150, 0], 1150.0)
    if n <= NBRK: x = C.ease((n - NFREEZE) / (NBRK - NFREEZE)); return C.lerp(k1[0], side[0], x), C.lerp(k1[1], side[1], x), 1150.0, (0, 0, -1.0)
    x = C.ease5(min(1.0, (n - NBRK) / (NHIT - NBRK - 4))); return C.lerp(side[0], k1[0], x), C.lerp(side[1], k1[1], x), 1150.0, (0, 0, -1.0)
def world_frame(n, p=None):
    eye, tgt, f, up = camera(min(n, NFREEZE)); cam = r3.Cam(eye, tgt, f, up=up)
    p = present(n) if p is None else p; grow = C.smooth(N0 + 10, NFREEZE - 10, n)
    rp, rc = ribbon_pts(p, grow)
    img, fr = D.render(cam, p, extra=(rp, rc, 0.85)); return L.grade(img, expo=1.1), fr, cam
@functools.lru_cache(maxsize=1)
def frozen():
    """the world at the freeze, as cards at their true 3D positions, with colour-matched anamorphic targets"""
    img, fr, cam = world_frame(NFREEZE); cd = CD
    tex = cd.tex_from_image(img)
    pos = fr.pos.copy(); ok = fr.mask
    # cell centre position = the world point at the cell centre (sky cells: far along their ray)
    d = r3.ray_dirs(cam); far = cam.eye.astype(np.float32) + d * 9000
    pos = np.where(ok[..., None], pos, far)
    cy = np.clip(cd.cy.astype(int), 0, 1079); cx = cd.cx.astype(int); P = pos[cy, cx]
    depth = np.linalg.norm(P - cam.eye.astype(np.float32), axis=1)
    # target: the causeway, first frame of the film, as seen by this camera; matching by luminance & hue order
    tgt_img = L.grade(C.tsample('causeway', Bq.causeway_t(0)), expo=0.92)
    ttex = cd.tex_from_image(tgt_img); fc = tex.mean(1); tc = ttex.mean(1)
    key = lambda c: np.round(c @ np.array([0.3, 0.59, 0.11]), 2) * 10 + np.arctan2(c[:, 2] - c[:, 1], c[:, 0] - c[:, 1]) * 0.01
    src_order = np.argsort(key(fc)); dst_order = np.argsort(key(tc)); match = np.empty(cd.n, int); match[src_order] = dst_order
    rng = np.random.default_rng(3)
    return dict(cam=cam, P=P.astype(np.float32), depth=depth.astype(np.float32), tex=tex, ttex=ttex, match=match,
                dir=rng.standard_normal((cd.n, 3)).astype(np.float32), delay=rng.uniform(0, 1, cd.n).astype(np.float32))
def card_rays(cam, cx, cy):
    d = np.stack([(cx - 960) / cam.f, (cy - 540) / cam.f, np.ones_like(cx)], 1) @ cam.R; return d / np.linalg.norm(d, axis=1, keepdims=True)
def frozen_frame(n):
    S = frozen(); cd = CD; cam0 = S['cam']; eye0 = cam0.eye.astype(np.float32)
    # rest: each card faces the camera at its world point, sized to cover its cell
    r0 = card_rays(cam0, cd.cx, cd.cy); sc0 = S['depth'] / (cam0.f * np.einsum('ij,j->i', r0, cam0.R[2]))
    P = S['P'].copy(); sc = sc0.copy()
    # separation: cards drift apart along the view ray and sideways, more with depth (time has stopped, space opens)
    u = C.smooth(NFREEZE, NBRK, n) - C.smooth(NBRK, NHIT - 6, n) * 0.0
    wc = S['depth'] < 8000; ctr = S['P'][wc].mean(0); rad = S['P'] - ctr; rad /= np.linalg.norm(rad, axis=1, keepdims=True) + 1e-6
    P = P + np.where(wc[:, None], (rad * 0.8 + S['dir'] * 0.35) * (S['depth'][:, None] * 0.018 * u), 0)
    # anamorphic: target = slot on the ray through the destination cell, at the card's own depth
    g = np.clip((n - NBRK + 6 - S['delay'] * 18) / 32.0, 0, 1); g = g * g * (3 - 2 * g)
    m = S['match']; tx, ty = cd.cx[m], cd.cy[m]; rt = card_rays(cam0, tx, ty)
    dpt = S['depth'] * (1 - 0.35 * np.sin(np.pi * g))           # pull in mid-flight (they cross the space between)
    Pt = eye0 + rt * S['depth'][:, None]; Pm = P * (1 - g[:, None]) + Pt * g[:, None]
    sct = S['depth'] / (cam0.f * np.einsum('ij,j->i', rt, cam0.R[2])); sc = sc0 * (1 - g) + sct * g
    # texture: world fragment -> destination pixels, in the last third of each card's flight
    w = np.clip((g - 0.55) / 0.45, 0, 1)[:, None, None]; tex = S['tex'] * (1 - w) + S['ttex'][m] * w
    # orientation: cards face the fixed camera (their local x/y = camera x/y): rotation that maps (1,0,0),(0,1,0) to cam axes
    Rm = cam0.R.T; ang = math.acos(max(-1.0, min(1.0, (np.trace(Rm) - 1) / 2)))
    ax = np.array([Rm[2, 1] - Rm[1, 2], Rm[0, 2] - Rm[2, 0], Rm[1, 0] - Rm[0, 1]]); ax = ax / (np.linalg.norm(ax) + 1e-9) * ang
    tumble = S['dir'] * (0.6 * u * (1 - g) * (S['depth'] < 8000))[:, None]
    rot = np.tile(ax, (cd.n, 1)).astype(np.float32) + tumble
    eye, tgt, f, up = camera(n); cam = r3.Cam(eye, tgt, f, up=up)
    near = (np.linalg.norm(Pm - cam.eye.astype(np.float32), axis=1) > 120) | (g > 0.9)       # nothing brushes the lens; nothing missing at the end
    Pts, col, sp = cd.points(Pm[near].astype(np.float32), rot[near].astype(np.float32), sc[near].astype(np.float32), tex[near])
    fr = r3.Frame(cam, bg=(0.0, 0.0, 0.0)).add(Pts, col, sp, minfp=1.0, maxfp=48)
    out = fr.img
    shade = (1 - C.smooth(NHIT - 20, NHIT, n))                 # a little light on the tumbling cards; none once aligned
    if shade > 0:
        lit = r3.shade(fr, None, amb=0.75, key=0.35, ao=0.0); out = out * (1 - shade) + lit * shade
    return out
def frame(n):
    if n < NFREEZE: img, fr, cam = world_frame(n); return L.finish(img, n)
    if n < NHIT: return L.finish(frozen_frame(n), n)
    # the present resumes: the causeway, from the frame it was rebuilt as
    t = Bq.causeway_t(0) + (n - NHIT) * 1.0
    return L.finish(L.grade(C.tsample('causeway', t), expo=0.92), n)
