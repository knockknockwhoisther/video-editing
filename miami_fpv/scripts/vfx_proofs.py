"""VFX proof frames for the vertical (1080x1920) directions. Stills, built from real 4K source frames.
Input: vfx_tests/frames/k_*.png (4K keyframes), burst_*.png (44.0-47.0 s at 8 fps, 4K).
Output: vfx_tests/V1..V5_*.png and vfx_tests/vertical_vfx_board.jpg. Run from miami_fpv/."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rembg import remove, new_session

F = "vfx_tests/frames/"; O = "vfx_tests/"; FONTS = "../graphics/fonts/"
VW, VH = 1080, 1920
SESS = new_session("isnet-general-use")

def load(p): return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
def save(a, p): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(p)
def mask_of(a):
    m = remove(Image.fromarray((a * 255).astype(np.uint8)), session=SESS, only_mask=True)
    return np.asarray(m).astype(np.float32) / 255
def vcrop(a, cx=None):  # 1215x2160 slice of 3840x2160, scaled to 1080x1920
    h, w = a.shape[:2]; cw = int(h * 9 / 16); cx = w // 2 if cx is None else int(cx)
    x0 = int(np.clip(cx - cw // 2, 0, w - cw))
    return cv2.resize(a[:, x0:x0 + cw], (VW, VH), interpolation=cv2.INTER_AREA), x0
def centroid_x(m): ys, xs = np.nonzero(m > .5); return xs.mean() if len(xs) else m.shape[1] / 2
def font(n, s): return ImageFont.truetype(FONTS + n, s)
def lum(a): return (a * [.2126, .7152, .0722]).sum(-1, keepdims=True)
def bloom(a, thr=.75, r=45, k=.6):
    b = np.clip(a - thr, 0, 1) / (1 - thr); b = cv2.GaussianBlur(b, (0, 0), r); return 1 - (1 - a) * (1 - k * b)
def radial_blur(a, c, n=24, z=.18):
    h, w = a.shape[:2]; acc = np.zeros_like(a)
    for i in range(n):
        s = 1 + z * i / n; M = cv2.getRotationMatrix2D(c, 0, s)
        acc += cv2.warpAffine(a, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    return acc / n
def glints(a, pts, size=90):
    img = Image.fromarray((a * 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    for (x, y, s) in pts:
        L = int(size * s)
        for k in range(6, 0, -1):
            al = int(30 * k / 6 + 20)
            d.line([x - L * k / 6, y, x + L * k / 6, y], fill=(255, 250, 230, al), width=max(1, 7 - k))
            d.line([x, y - L * k / 6, x, y + L * k / 6], fill=(255, 250, 230, al), width=max(1, 7 - k))
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(255, 255, 255, 230))
    return np.asarray(img).astype(np.float32) / 255
def text_rgba(txt, fnt, size, fill, stroke=0, sfill=(0, 0, 0)):
    f = font(fnt, size); bb = f.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (bb[2] + 20, bb[3] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return np.asarray(im).astype(np.float32) / 255
def over(dst, rgba, x, y):
    h, w = rgba.shape[:2]; H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    s = rgba[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4]
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a; return dst
def tag(a, t1, t2):
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, VH - 150, VW, VH], fill=(0, 0, 0, 170))
    d.text((40, VH - 135), t1, font=font("Anton-Regular.ttf", 54), fill=(255, 196, 0))
    d.text((42, VH - 62), t2, font=font("IBMPlexMono-Medium.ttf", 24), fill=(235, 235, 235))
    return np.asarray(img).astype(np.float32) / 255

# ---------- V1 CLONE TRAIL: background-aligned car clones ----------
def v1():
    """Chain SIFT homographies frame-to-frame (24 fps, 44.5-46.0 s) on the background only,
    warp earlier frames' cut-out car into the last frame's view -> clone trail on the tarmac."""
    N = 36; fr = [load(F + f"b24_{i:02d}.png") for i in range(1, N + 1)]; ms = [mask_of(x) for x in fr]
    sift = cv2.SIFT_create(4000); bf = cv2.BFMatcher(); s = .25
    def gray(x): return cv2.resize(cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY), None, fx=s, fy=s)
    def bgm(m): return cv2.resize(((m < .2) * 255).astype(np.uint8), None, fx=s, fy=s)
    feats = [sift.detectAndCompute(gray(x), bgm(m)) for x, m in zip(fr, ms)]
    Hs = []
    for i in range(N - 1):
        (ka, da), (kb, db) = feats[i], feats[i + 1]
        good = [m for m, n in bf.knnMatch(da, db, k=2) if m.distance < .75 * n.distance]
        src = np.float32([ka[m.queryIdx].pt for m in good]) / s; dst = np.float32([kb[m.trainIdx].pt for m in good]) / s
        Hs.append(cv2.findHomography(src, dst, cv2.RANSAC, 6.0)[0])
    R = 8; ref = fr[R]; mref = ms[R]; h, w = ref.shape[:2]; out = ref.copy()
    picks = [35, 31, 27, 23, 19, 15, 12]            # later cars warped back into frame R's view (ahead on the road)
    for n, i in enumerate(picks):
        Hc = np.eye(3)
        for j in range(R, i): Hc = Hs[j] @ Hc        # R -> i
        Hc = np.linalg.inv(Hc)                       # i -> R
        aw = cv2.warpPerspective(fr[i], Hc, (w, h)); mw = cv2.warpPerspective(ms[i], Hc, (w, h))[..., None]
        age = 1 - n / len(picks)                     # farthest-ahead = faintest "future" ghost
        tint = aw * (1 - .5 * age) + np.array([1.0, .1, .45]) * .5 * age
        alpha = np.clip(mw, 0, 1) * (.95 - .5 * age); out = out * (1 - alpha) + tint * alpha
    out = out * (1 - mref[..., None]) + ref * mref[..., None]
    ys, xs = np.nonzero(out[..., 0] > -1)
    v, _ = vcrop(out, centroid_x(mref) + 420); v = bloom(v, .8, 30, .4)
    save(tag(v, "CLONE TRAIL", "car cut out · tracked to the road · future positions as ghosts"), O + "V1_clone_trail.png")

# ---------- V2 DISCO ISOLATION: subject in colour, world duotone, light rays, glints ----------
def v2():
    a = load(F + "k_26.0.png"); m = mask_of(a); cx = centroid_x(m)
    v, x0 = vcrop(a, cx); mv = cv2.resize(m[:, x0:x0 + 1215], (VW, VH))[..., None]
    mv = cv2.GaussianBlur(mv, (0, 0), 2)[..., None] if mv.ndim == 2 else cv2.GaussianBlur(mv[..., 0], (0, 0), 2)[..., None]
    L = lum(v); duo = (1 - L) * np.array([.03, .10, .22]) + L * np.array([.20, .95, .92])  # navy -> Miami teal
    world = duo * .9
    ys, xs = np.nonzero(mv[..., 0] > .5); c = (float(xs.mean()), float(ys.mean()))
    rays_src = v * mv + np.clip(v - .7, 0, 1) * 2.5 * (1 - mv)        # subject + water highlights
    rays = radial_blur(rays_src, c, 28, .30) * np.array([1.0, .85, .6]) * .9 * (1 - mv)
    comp = world * (1 - mv) + v * 1.08 * mv
    comp = 1 - (1 - comp) * (1 - np.clip(rays, 0, 1))
    comp = bloom(comp, .7, 40, .55)
    comp = glints(comp, [(c[0] + 120, c[1] - 160, 1.3), (c[0] - 260, c[1] + 300, .8), (c[0] + 330, c[1] + 120, .6), (180, 420, .7), (880, 1300, .9)])
    save(tag(comp, "DISCO ISOLATION", "subject keeps colour · world duotone · light rays + glints on beat"), O + "V2_disco_isolation.png")

# ---------- V3 KALEIDO SPIRAL: mirror-world on the car-park helix ----------
def v3():
    a = load(F + "k_13.0.png"); v, _ = vcrop(a, 1920)
    h, w = v.shape[:2]; cy, cx = h / 2, w / 2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx ** 2 + dy ** 2); th = np.arctan2(dy, dx)
    seg = 2 * np.pi / 8; t = np.mod(th, seg); t = np.where(t > seg / 2, seg - t, t)  # 8-fold mirror
    t = t + 0.25 * np.log1p(r / 200)                                                 # slight twist
    sx = (cx + r * np.cos(t) * .9).astype(np.float32); sy = (cy + r * np.sin(t) * .9).astype(np.float32)
    k = cv2.remap(v, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    k = k * np.array([1.05, .95, 1.1]); k = bloom(k, .72, 35, .5)
    vign = 1 - .55 * np.clip(r / (h * .62), 0, 1) ** 2; k = k * vign[..., None]
    t1 = text_rgba("DANCE", "RubikMonoOne-Regular.ttf", 150, (255, 205, 40, 255), 6, (120, 10, 30))
    k = over(k, t1, int(cx - t1.shape[1] / 2), int(cy - t1.shape[0] / 2))
    save(tag(k, "KALEIDO SPIRAL", "car-park helix folded 8 ways · spins on the beat"), O + "V3_kaleido_spiral.png")

# ---------- V4 STACK BREAKOUT: three 16:9 panels, car breaks out of its frame ----------
def v4():
    comp = np.zeros((VH, VW, 3), np.float32) + .04
    pw, ph = VW - 80, int((VW - 80) * 9 / 16); gap = 40; y0 = (VH - 150 - 3 * ph - 2 * gap) // 2
    srcs = ["k_8.0.png", "k_46.0.png", "k_26.0.png"]; boxes = []
    for i, s in enumerate(srcs):
        a = load(F + s); p = cv2.resize(a, (pw, ph), interpolation=cv2.INTER_AREA)
        y = y0 + i * (ph + gap); comp[y:y + ph, 40:40 + pw] = p; boxes.append((40, y))
    # middle panel: car scaled up 1.5x from its own frame so it overlaps panel borders
    a = load(F + "k_46.0.png"); m = mask_of(a)
    ys, xs = np.nonzero(m > .4); x1, x2, y1, y2 = xs.min(), xs.max(), ys.min(), ys.max()
    pad = 30; crop = a[y1 - pad:y2 + pad, x1 - pad:x2 + pad]; mc = m[y1 - pad:y2 + pad, x1 - pad:x2 + pad]
    sc = pw / a.shape[1] * 3.1; cw, ch = int(crop.shape[1] * sc), int(crop.shape[0] * sc)
    crop = cv2.resize(crop, (cw, ch)); mc = cv2.resize(mc, (cw, ch))
    cxp = 40 + int(((x1 + x2) / 2) / a.shape[1] * pw); cyp = boxes[1][1] + int(((y1 + y2) / 2) / a.shape[0] * ph)
    sh = cv2.GaussianBlur(mc, (0, 0), 18)[..., None] * .6                 # drop shadow
    X, Y = cxp - cw // 2, boxes[1][1] - int(ch * .42)
    comp = over(comp, np.dstack([np.zeros_like(crop), sh]), X + 25, Y + 40)
    comp = over(comp, np.dstack([crop, mc[..., None]]), X, Y)
    for (bx, by) in boxes:  # thin frame lines drawn under the breakout car? draw before -> redo order
        pass
    img = Image.fromarray((np.clip(comp, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    for i, (bx, by) in enumerate(boxes):
        d.text((bx + 12, by + 8), ["01 SMOKE", "02 DRIFT", "03 WATER"][i], font=font("IBMPlexMono-Medium.ttf", 26), fill=(255, 196, 0))
    comp = np.asarray(img).astype(np.float32) / 255
    save(tag(comp, "STACK BREAKOUT", "3 moments at once · on the drop the car leaves its panel"), O + "V4_stack_breakout.png")

# ---------- V5 WORLD TYPE: lettering laid on the tarmac, car drives over it ----------
def v5():
    a = load(F + "k_46.0.png"); m = mask_of(a); h, w = a.shape[:2]
    # text plane: approximate road-plane perspective for this frame (hand-placed quad; tracked per frame in the edit)
    txt = text_rgba("DANCE", "Anton-Regular.ttf", 420, (255, 214, 0, 235))
    th, tw = txt.shape[:2]
    src = np.float32([[0, 0], [tw, 0], [tw, th], [0, th]])
    dst = np.float32([[1330, 230], [2330, 30], [2520, 700], [1360, 930]])
    Hm = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(txt, Hm, (w, h))
    paint = warped[..., :3] * (.75 + .25 * lum(a))                    # pick up road shading
    noise = np.random.default_rng(1).random((h, w))[..., None]
    al = warped[..., 3:4] * (.8 + .2 * (noise > .25))                  # worn road-paint texture
    out = a * (1 - al) + paint * al
    out = out * (1 - m[..., None]) + a * m[..., None]                  # car occludes the lettering
    v, _ = vcrop(out, 1900); v = bloom(v, .8, 30, .35)
    save(tag(v, "WORLD TYPE", "lyrics painted into the scene · tracked to the road · car drives over"), O + "V5_world_type.png")

if __name__ == "__main__":
    for f in (v1, v2, v3, v4, v5): f(); print("done", f.__name__)
    ims = [Image.open(O + n).resize((360, 640), Image.LANCZOS) for n in
           ("V1_clone_trail.png", "V2_disco_isolation.png", "V3_kaleido_spiral.png", "V4_stack_breakout.png", "V5_world_type.png")]
    b = Image.new("RGB", (5 * 372 + 12, 664), (14, 14, 16))
    for i, im in enumerate(ims): b.paste(im, (12 + i * 372, 12))
    b.save(O + "vertical_vfx_board.jpg", quality=90)
