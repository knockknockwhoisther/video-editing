"""Per-frame rotoscoping for NATIVE RESOLUTION: a template tracker moves a box with the subject; inside an expanded
crop GrabCut separates the subject (bright low-saturation spray/smoke forced to probable background; the previous
frame's mask seeds probable foreground). Masks saved as 1920x1080 PNG in build/masks/<name>/f#####.png."""
import cv2, numpy as np, os, sys
JOBS = {  # name: (first, last, seed frame, seed box x0,y0,x1,y1 in 1080 space)
    'rider_S11': (524, 573, 524, (560, 455, 770, 690)),
    'car_S11':   (524, 573, 524, (1470, 150, 1580, 200)),
    'car_S04':   (176, 212, 176, (320, 300, 1700, 575)),
    'rider_S12': (645, 690, 645, (870, 370, 1090, 590)),
}
SRC = '/home/user/video-editing/fpv_stress_test/cache/src1k'; OUT = '/home/user/video-editing/should_not_exist/native_resolution/build/masks'
def load(f): return cv2.imread(f'{SRC}/f{f:05d}.jpg')
sheet = []
for name, (a, b, sf, (x0, y0, x1, y1)) in JOBS.items():
    os.makedirs(f'{OUT}/{name}', exist_ok=True)
    w, h = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    T = cv2.cvtColor(load(sf), cv2.COLOR_BGR2GRAY)[y0:y1, x0:x1].astype(np.float32); prev = None
    for f in range(a, b + 1):
        im = load(f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if f != sf:
            sr = 60; xa, ya = int(max(0, cx - w / 2 - sr)), int(max(0, cy - h / 2 - sr)); xb, yb = int(min(1920, cx + w / 2 + sr)), int(min(1080, cy + h / 2 + sr))
            res = cv2.matchTemplate(g[ya:yb, xa:xb], T, cv2.TM_CCOEFF_NORMED); _, _, _, ml = cv2.minMaxLoc(res)
            cx, cy = xa + ml[0] + w / 2, ya + ml[1] + h / 2
            Tn = g[int(cy - h / 2):int(cy - h / 2) + h, int(cx - w / 2):int(cx - w / 2) + w]
            if Tn.shape == T.shape: T = 0.75 * T + 0.25 * Tn
        bx0, by0, bx1, by1 = int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2)
        m = np.full((1080, 1920), cv2.GC_BGD, np.uint8); m[max(0, by0):by1, max(0, bx0):bx1] = cv2.GC_PR_FGD
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); spray = (hsv[..., 1] < 40) & (hsv[..., 2] > 150)
        m[(m == cv2.GC_PR_FGD) & spray] = cv2.GC_PR_BGD
        if prev is not None:
            core = cv2.erode(prev, np.ones((7, 7), np.uint8)) > 0; m[core & (m != cv2.GC_BGD)] = cv2.GC_FGD if name.startswith('car_S04') else cv2.GC_PR_FGD
        mg = 40; ca, cb = max(0, by0 - mg), min(1080, by1 + mg); da, db = max(0, bx0 - mg), min(1920, bx1 + mg)
        sub = m[ca:cb, da:db].copy(); bg_, fg_ = np.zeros((1, 65)), np.zeros((1, 65))
        try: cv2.grabCut(im[ca:cb, da:db], sub, None, bg_, fg_, 4, cv2.GC_INIT_WITH_MASK)
        except cv2.error: pass
        mk = np.zeros((1080, 1920), np.uint8); mk[ca:cb, da:db] = np.where((sub == 1) | (sub == 3), 255, 0)
        mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        n_, lab, st, _ = cv2.connectedComponentsWithStats(mk)
        if n_ > 1: keep = 1 + np.argmax(st[1:, 4]); mk = np.where(lab == keep, 255, 0).astype(np.uint8)
        prev = mk; cv2.imwrite(f'{OUT}/{name}/f{f:05d}.png', mk)
        if f in (a, (a + b) // 2, b):
            v = im.copy(); v[mk == 0] = (v[mk == 0] * 0.25).astype(np.uint8); cv2.rectangle(v, (bx0, by0), (bx1, by1), (0, 0, 255), 2)
            sheet.append(cv2.resize(v, (640, 360)))
    print(name, 'done')
cv2.imwrite('/tmp/claude-0/s/585039665907/scratchpad/nr_roto.jpg', np.vstack([np.hstack(sheet[i:i + 3]) for i in range(0, len(sheet), 3)]))
