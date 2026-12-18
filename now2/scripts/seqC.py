"""SEQUENCE C (film 695-908): THE IMAGE REBUILDS ITSELF.
The donut shot is laid exactly where D's overhead camera sees the ground, as 8,160 cards in the same 3D world.
It peels from its edges inward: cards curl up toward the lens, drift along the shot's own optical flow (the spin), and
each one slips into its own moment of the donut. Beneath the image the road with ZINDAGI carved into it is revealed.
The car holds out longest; then its cards lift, hover, and land in the trenches, tiling the floors of the letters
with moments of the car. The destroyed image becomes the word."""
import numpy as np, cv2, math, functools
import core as C, look as L, r3, frag, seqD as D
N0, NPEEL, NCAR, NLAND, N1 = 695, 750, 806, 846, 908
F = frag.F; Z0 = 2150.0; ZF = 2200.0 + D.DZ
CD = frag.Cards(16)
def donut_t(n):
    if n < NPEEL: return 1.0 + (n - N0) * 0.5
    return 1.0 + (NPEEL - N0) * 0.5 + (n - NPEEL) * 0.12            # time slows as the image comes apart
def cam_top(): eye, tgt, f, up = D.camera(D.N0); return r3.Cam(eye, tgt, f, up=up)
@functools.lru_cache(maxsize=1)
def setup():
    cd = CD; rng = np.random.default_rng(7)
    car = C.matte('donut', 12.0); carc = cv2.resize(car, (cd.nx, cd.ny), interpolation=cv2.INTER_AREA).ravel() > 0.35
    # an organic tear front: far from the car first, shaped by smooth noise (no rectangles, no per-card jitter)
    dist = cv2.distanceTransform((car < 0.3).astype(np.uint8), cv2.DIST_L2, 5); dist = cv2.resize(dist, (cd.nx, cd.ny), interpolation=cv2.INTER_AREA).ravel()
    nz = cv2.GaussianBlur(rng.standard_normal((cd.ny, cd.nx)).astype(np.float32), (0, 0), 5).ravel(); nz /= np.abs(nz).max()
    dn = np.clip(dist / np.percentile(dist, 99), 0, 1)
    start = NPEEL + 56 * (1 - dn) + 14 * nz
    start[carc] = NCAR
    off = rng.uniform(-14, 14, cd.n).astype(np.float32)                                         # each card's own moment
    fl = C.FL('donut')[14].astype(np.float32); fx = cv2.resize(fl[..., 0], (cd.nx, cd.ny)).ravel(); fy = cv2.resize(fl[..., 1], (cd.nx, cd.ny)).ravel()
    fdir = np.stack([fx, fy], 1); fdir /= np.linalg.norm(fdir, axis=1, keepdims=True) + 1e-6
    rad = np.stack([cd.cx - 960, cd.cy - 540], 1); rad /= np.linalg.norm(rad, axis=1, keepdims=True) + 1e-6
    axis = np.stack([-rad[:, 1], rad[:, 0], np.zeros(cd.n)], 1).astype(np.float32)             # curl about the tangent of the front
    # landing targets: a 16 px screen grid over the letter floors, seen by the overhead camera at depth ZF
    cam = cam_top(); fu, fv, _ = D.floor_pts(2.0); fx_, fy_ = D.to_world(fu, fv); Pw = np.stack([fx_, fy_, np.full(len(fx_), D.DZ)], 1)
    pc = Pw @ cam.R.T + cam.t; su = pc[:, 0] / pc[:, 2] * cam.f + 960; sv = pc[:, 1] / pc[:, 2] * cam.f + 540
    m = np.zeros((cd.ny, cd.nx), np.float32); np.add.at(m, (np.clip((sv / 16).astype(int), 0, cd.ny - 1), np.clip((su / 16).astype(int), 0, cd.nx - 1)), 1)
    cells = np.argwhere(m > 6); tgt = np.stack([(cells[:, 1] + 0.5) * 16, (cells[:, 0] + 0.5) * 16], 1)
    ci = np.nonzero(carc)[0]; k = min(len(ci), len(tgt))
    # car cards -> letter cells, matched by order along the reading direction so the car flows into the word
    oc = np.argsort(cd.cx[ci] + 0.3 * cd.cy[ci]); ot = np.argsort(tgt[:, 0] + 0.3 * tgt[:, 1])
    land = np.full(cd.n, -1); land[ci[oc[:k]]] = ot[:k]
    return dict(carc=carc, start=start, off=off, fdir=fdir, axis=axis, tgt=tgt, land=land, hover=rng.uniform(-1, 1, (cd.n, 3)).astype(np.float32))
def cam_to_world(cam, Pc): return (Pc - cam.t) @ cam.R
def cards(n):
    S = setup(); cd = CD; cam = cam_top()
    a = np.clip((n - S['start']) / 46.0, 0, 1).astype(np.float32); ae = a * a * (3 - 2 * a)
    # textures: each card at its own time
    tcard = donut_t(n) + S['off'] * ae; tcard = np.where(S['carc'] & (n >= NCAR), 11.0 + S['off'] * 0.25 * ae, tcard)   # the car is remembered as it was, before the smoke
    tm = np.repeat(np.repeat(tcard.reshape(cd.ny, cd.nx), 16, 0), 16, 1)[:1080]
    img = C.tsample('donut', np.clip(tm, 0, 33.9)); tex = cd.tex_from_image(img)
    Z = np.full(cd.n, Z0, np.float32); X = (cd.cx - 960) * Z0 / F; Y = (cd.cy - 540) * Z0 / F; sc = np.full(cd.n, Z0 / F, np.float32)
    rot = S["axis"] * (ae * 0.55)[:, None]
    # world cards: rise toward the lens along the flow, curl, leave
    w = ~S['carc']; lift = ae ** 1.6
    Z = np.where(w, Z0 - lift * 3000, Z); X = X + np.where(w, S['fdir'][:, 0] * lift * 900, 0); Y = Y + np.where(w, S['fdir'][:, 1] * lift * 900, 0)
    # car cards: lift and hover, then land in the letters (or leave, if there is no cell for them)
    c = S['carc']; ln = S['land'] >= 0
    if n >= NCAR:
        # the car lifts off the road as one intact image, then pours into the word in reading order
        h = C.smooth(NCAR, NCAR + 30, n); Zh = Z0 - 520 * h
        t = S['tgt'][np.maximum(S['land'], 0)]; Xt = (t[:, 0] - 960) * ZF / F; Yt = (t[:, 1] - 540) * ZF / F
        order = np.where(ln, S['land'], 0) / max(1, len(S['tgt'])); gs = NLAND + order * 34
        g = np.clip((n - gs) / 16.0, 0, 1); g = g * g * (3 - 2 * g)
        Xc = np.where(ln, X * (1 - g) + Xt * g, X + S['fdir'][:, 0] * 900 * g); Yc = np.where(ln, Y * (1 - g) + Yt * g, Y + S['fdir'][:, 1] * 900 * g)
        Zc = np.where(ln, Zh * (1 - g) + ZF * g - 260 * np.sin(np.pi * g), Zh - 2200 * g)
        rc = np.where(ln[:, None], S['axis'] * (np.sin(np.pi * g) * 1.2)[:, None], S['hover'] * 2.5 * g[:, None])
        scc = np.where(ln, (Z0 / F) * (1 - g) + (ZF / F) * g, Z0 / F)
        X = np.where(c, Xc, X); Y = np.where(c, Yc, Y); Z = np.where(c, Zc, Z); rot = np.where(c[:, None], rc, rot); sc = np.where(c, scc, sc)
    if n > N1:                                       # in D the landed moments sink into the floor and become the floor
        Z = np.where(c & ln, ZF + (n - N1) * 3.0, Z)
    keep = Z > 700
    P, col, sp = cd.points(np.stack([X, Y, Z], 1)[keep].astype(np.float32), rot[keep].astype(np.float32), sc[keep], tex[keep])
    # (cards were built in screen-camera coordinates; that frame is the overhead camera of D)
    Pc = P; Pw = cam_to_world(cam, Pc.astype(np.float64)).astype(np.float32)
    return Pw, col, sp
def frame(n):
    flat = C.tsample('donut', donut_t(n)) if n < NPEEL + 12 else None
    if n < NPEEL: return L.finish(L.grade(flat, expo=1.05), n)
    cam = cam_top(); Pw, col, sp = cards(n)
    img, fr = D.render(cam, D.present(D.N0), extra=(Pw, col, sp), amb=0.72, key=0.38)
    out = L.grade(img, expo=1.1)
    if flat is not None:                                    # the light arrives in the world before the image comes apart
        b = C.smooth(NPEEL, NPEEL + 12, n); out = L.grade(flat, expo=1.05) * (1 - b) + out * b
    return L.finish(out, n)
