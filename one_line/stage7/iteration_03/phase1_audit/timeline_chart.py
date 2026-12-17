"""Timeline chart: where each source shot is on screen across the 25 s, coloured by how far its pixels are enlarged
(median of on-screen samples, worst use in that frame, with the 1920x804 upload).  Uses logs/mag_*of4.jsonl (every 3rd frame)."""
import json, glob, os, collections, sys
DIV = float(sys.argv[1]) if len(sys.argv) > 1 else 3.0
TAGN = "1920x804 upload" if DIV == 3 else "current 640x268 source"
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf"
f14, f12, f18 = (ImageFont.truetype(FONT, s) for s in (14, 12, 18))
SEQ = [("S1", 0.0, 4.884), ("S2", 4.884, 7.326), ("S3", 7.326, 9.768), ("S4", 9.768, 12.821), ("S5", 12.821, 17.094),
       ("S6", 17.094, 18.926), ("S7", 18.926, 21.978), ("S8", 21.978, 25.0)]
cell = collections.defaultdict(dict)       # shot -> frame -> (mag1920, area)
for p in glob.glob(os.path.join(HERE, "logs", "mag_*of4.jsonl")):
    for ln in open(p):
        d = json.loads(ln)
        for dr in d["draws"]:
            shot, site, iw, ih, mag, area, magx, n = dr[:8]
            k = (shot[0], shot[1]); a = 1.0 if area == -1 else area
            m0, a0 = cell[k].get(d["f"], (0, 0))
            if a >= 0.01:
                cell[k][d["f"]] = (max(m0, mag / DIV), max(a0, a))
            elif d["f"] not in cell[k]:
                cell[k][d["f"]] = (0, a)
shots = sorted(cell)
L, PX, RH, TOP = 190, 44, 30, 70
W = L + int(25 * PX) + 20; H = TOP + RH * len(shots) + 120
im = Image.new("RGB", (W, H), (238, 236, 230)); dr = ImageDraw.Draw(im)
dr.text((12, 10), f"ONE LINE 2C - where each source shot is on screen, and how much it is enlarged ({TAGN})", font=f18, fill=(20, 20, 20))
for sid, a, b in SEQ:
    x0, x1 = L + a * PX, L + b * PX
    dr.rectangle([x0, TOP - 26, x1, TOP + RH * len(shots)], outline=(170, 168, 160))
    dr.text((x0 + 4, TOP - 24), sid, font=f14, fill=(20, 20, 20))


def col(m, a):
    if m == 0:
        return (190, 188, 182)                  # on screen but under 1% of the frame
    if m <= 1.0:
        return (60, 60, 60)
    if m <= 2.0:
        return (226, 150, 40)
    return (225, 6, 60)


for i, k in enumerate(shots):
    y = TOP + i * RH
    dr.text((10, y + 8), f"SHOT {k[0]:.1f}-{k[1]:.1f}", font=f12, fill=(20, 20, 20))
    for f, (m, a) in cell[k].items():
        x = L + f / 30 * PX
        dr.rectangle([x, y + 5, x + PX * 3 / 30, y + RH - 5], fill=col(m, a))
    dr.line([L, y + RH, W - 20, y + RH], fill=(215, 213, 206))
for s in range(26):
    x = L + s * PX
    dr.text((x - 4, TOP + RH * len(shots) + 6), str(s), font=f12, fill=(60, 60, 60))
yl = H - 70
for j, (c, t) in enumerate([((60, 60, 60), "<= 1.0x  native or reduced"), ((226, 150, 40), "1-2x enlarged"),
                            ((225, 6, 60), "> 2x enlarged"), ((190, 188, 182), "visible, < 1% of frame")]):
    x = 12 + j * 300
    dr.rectangle([x, yl, x + 22, yl + 16], fill=c); dr.text((x + 30, yl), t, font=f14, fill=(20, 20, 20))
dr.text((12, yl + 30), "reel seconds; sampled every 3rd frame; magnification = screen px per source px (median of visible samples, worst use that frame)",
        font=f12, fill=(80, 80, 80))
im.save(os.path.join(HERE, "sheets", f"timeline_shots_magnification_{'1920' if DIV == 3 else '640'}.png"))
print("ok", len(shots))
