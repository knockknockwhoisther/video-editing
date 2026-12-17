"""PIL line charts for the camera / motion audit (no matplotlib here)."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FONT = "/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf"
SEQ = [("S1", 0, 4.884), ("S2", 4.884, 7.326), ("S3", 7.326, 9.768), ("S4", 9.768, 12.821), ("S5", 12.821, 17.094),
       ("S6", 17.094, 18.926), ("S7", 18.926, 21.978), ("S8", 21.978, 25)]
PAPER, INK, RED, GREY = (238, 236, 230), (20, 20, 20), (225, 6, 60), (150, 150, 145)


def panel(d, box, series, title, ylim, t0=0, t1=25, ft=None, marks=()):
    x0, y0, x1, y1 = box
    fs = ft or ImageFont.truetype(FONT, 18)
    for i, (n, a, b) in enumerate(SEQ):
        if b < t0 or a > t1:
            continue
        xa = x0 + (max(a, t0) - t0) / (t1 - t0) * (x1 - x0); xb = x0 + (min(b, t1) - t0) / (t1 - t0) * (x1 - x0)
        if i % 2:
            d.rectangle([xa, y0, xb, y1], fill=(228, 226, 219))
        d.text((xa + 4, y0 + 2), n, fill=GREY, font=fs)
    d.rectangle(box, outline=INK)
    d.text((x0, y0 - 24), title, fill=INK, font=fs)
    lo, hi = ylim
    Y = lambda v: y1 - (np.clip(v, lo, hi) - lo) / (hi - lo) * (y1 - y0)
    X = lambda t: x0 + (t - t0) / (t1 - t0) * (x1 - x0)
    if lo < 0 < hi:
        d.line([x0, Y(0), x1, Y(0)], fill=GREY)
    for k in np.arange(t0, t1 + 1e-6, 1.0 if t1 - t0 > 6 else 0.25):
        d.line([X(k), y1, X(k), y1 + 5], fill=INK)
        if t1 - t0 <= 6 or int(k) % 2 == 0:
            d.text((X(k) - 10, y1 + 6), f"{k:g}", fill=INK, font=fs)
    d.text((x1 + 6, y0 - 8), f"{hi:g}", fill=GREY, font=fs); d.text((x1 + 6, y1 - 12), f"{lo:g}", fill=GREY, font=fs)
    for t, lab in marks:
        if t0 <= t <= t1:
            d.line([X(t), y0, X(t), y1], fill=(120, 120, 200)); d.text((X(t) + 3, y1 - 22), lab, fill=(80, 80, 170), font=fs)
    for ts, vs, col, w, lab in series:
        ts, vs = np.asarray(ts), np.asarray(vs)
        m = (ts >= t0) & (ts <= t1)
        pts = list(zip(X(ts[m]), Y(vs[m])))
        if len(pts) > 1:
            d.line(pts, fill=col, width=w)
    lx = x0 + 10
    for ts, vs, col, w, lab in series:
        d.line([lx, y0 + 34, lx + 30, y0 + 34], fill=col, width=4); d.text((lx + 36, y0 + 24), lab, fill=INK, font=fs)
        lx += 60 + 11 * len(lab)


def chart(path, panels, W=2400, ph=300, t0=0, t1=25, title=""):
    H = 70 + len(panels) * (ph + 70)
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.text((40, 16), title, fill=INK, font=ImageFont.truetype(FONT, 24))
    for i, p in enumerate(panels):
        y = 90 + i * (ph + 70)
        panel(d, (90, y, W - 110, y + ph), *p, t0=t0, t1=t1)
    im.save(path)
