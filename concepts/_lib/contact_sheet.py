"""concepts/concept_comparison.jpg — frames grabbed from the RENDERED experiment mp4s (not from build stills)."""
import os, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "..", "graphics", "fonts")
CONCEPTS = [("concept_01", "01  THE LINE", "Swiss editorial · one measured line · match cuts by geometry"),
            ("concept_02", "02  AFTERIMAGE", "time as material · chronophotography · retinal afterimage logo"),
            ("concept_03", "03  PRINT RUN", "risograph / xerox fanzine · stop motion · printed in passes"),
            ("concept_04", "04  ONE TAKE", "zero cuts · droste dive · 3D corridor · anamorphic logo")]
FRACS = [0.18, 0.55, 0.93]
TW, TH = 168, 299
GAP, EXP_GAP = 6, 22
LEFT = 300
ROW_H = TH + 70


def grab(mp4, t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{TW}x{TH}", "-"], capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(out, np.uint8).reshape(TH, TW, 3))


def dur(mp4):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                                capture_output=True, text=True).stdout)


def font(name, size, wght=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


W = LEFT + 3 * (3 * TW + 2 * GAP) + 2 * EXP_GAP + 30
H = 120 + 4 * ROW_H + 30
sheet = Image.new("RGB", (W, H), (14, 14, 14))
d = ImageDraw.Draw(sheet)
F_T = font("Inter-VF.ttf", 34, 800); F_H = font("Inter-VF.ttf", 26, 800); F_S = font("IBMPlexMono-Regular.ttf", 14)
d.text((30, 30), "SUPERBIKE REEL — FOUR CREATIVE DIRECTIONS", font=F_T, fill=(240, 240, 240))
d.text((30, 76), "frames grabbed from the rendered experiment videos · 3 experiments × 3 moments per direction",
       font=F_S, fill=(150, 150, 150))
for r, (cdir, title, sub) in enumerate(CONCEPTS):
    y = 120 + r * ROW_H
    d.text((30, y + 4), title, font=F_H, fill=(240, 240, 240))
    words, line, ly = sub.split(" "), "", y + 48
    for w_ in words:
        if d.textlength(line + w_ + " ", font=F_S) > LEFT - 50:
            d.text((30, ly), line, font=F_S, fill=(160, 160, 160)); ly += 20; line = ""
        line += w_ + " "
    d.text((30, ly), line, font=F_S, fill=(160, 160, 160))
    mp4s = sorted(glob.glob(os.path.join(ROOT, cdir, "C0*_E*.mp4")))
    x = LEFT
    for mp4 in mp4s:
        D = dur(mp4)
        for k, fr in enumerate(FRACS):
            sheet.paste(grab(mp4, fr * D), (x, y))
            x += TW + GAP
        name = os.path.basename(mp4)[:-4]
        d.text((x - 3 * (TW + GAP), y + TH + 8), name, font=F_S, fill=(200, 200, 200))
        x += EXP_GAP - GAP
out = os.path.join(ROOT, "concept_comparison.jpg")
sheet.save(out, quality=92)
print(out, sheet.size)
