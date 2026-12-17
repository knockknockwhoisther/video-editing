"""one_line/ONE_LINE_contact_sheet.jpg: frames grabbed from the RENDERED experiment mp4s (not build stills)."""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(HERE, "..", "graphics", "fonts")
EXPS = [("A_continuous_line", "A  THE CONTINUOUS LINE", "editorial page · tracked racing line · page tilts into a world",
         [0.4, 2.2, 3.6, 4.7, 4.95, 5.3, 5.95]),
        ("B_spatial_dive", "B  THE SPATIAL DIVE", "banking chase · the visor opens · black corridor of footage · time split",
         [0.6, 1.9, 2.25, 2.36, 3.2, 4.3, 6.0]),
        ("C_type_architecture", "C  TYPOGRAPHY AS ARCHITECTURE", "THROTTLE from the sky · letters stand · through the counter of the O",
         [0.3, 1.55, 1.95, 2.7, 3.9, 4.45, 5.4]),
        ("D_logo_transformation", "D  THE LOGO TRANSFORMATION", "pivot to 62.2° · lines at four depths · align · lock on the cut",
         [0.45, 0.85, 1.9, 2.6, 3.3, 3.72, 5.6])]
TW, TH = 200, 356
GAP = 8
LEFT = 420
ROW_H = TH + 64
PAPER = (238, 236, 230)
INK = (20, 20, 20)
RED = (225, 6, 60)


def grab(mp4, t):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", mp4, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", f"{TW}x{TH}", "-"], capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(out, np.uint8).reshape(TH, TW, 3))


def font(name, size, wght=None, wdth=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if wght:
        try:
            axes = f.get_variation_axes()
            vals = []
            for a in axes:
                nm = a.get("name", b"")
                nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                vals.append(wdth if ("idth" in nm and wdth) else (wght if "eight" in nm else a["default"]))
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    return f


def main():
    n = max(len(e[3]) for e in EXPS)
    W = LEFT + n * TW + (n - 1) * GAP + 40
    H = 150 + len(EXPS) * ROW_H + 40
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    big = font("Archivo-VF.ttf", 60, 900, 62)
    mono = font("IBMPlexMono-Regular.ttf", 17)
    mono_b = font("IBMPlexMono-Medium.ttf", 20)
    d.text((40, 36), "ONE LINE", fill=INK, font=big)
    d.text((40, 108), "STAGE 3 · FOUR EXPERIMENTS · FRAMES FROM THE RENDERED MP4s (TIME IN SECONDS)", fill=INK, font=mono)
    d.line([(40, 136), (W - 40, 136)], fill=RED, width=4)
    for r, (name, title, sub, ts) in enumerate(EXPS):
        y = 160 + r * ROW_H
        mp4 = os.path.join(HERE, "experiments", name + ".mp4")
        d.text((40, y + 4), title, fill=INK, font=mono_b)
        words, line, yy = sub.split(" · "), "", y + 44
        for wd in words:
            d.text((40, yy), wd, fill=(90, 88, 84), font=mono)
            yy += 24
        for i, t in enumerate(ts):
            x = LEFT + i * (TW + GAP)
            im.paste(grab(mp4, t), (x, y))
            d.text((x, y + TH + 6), f"{t:.2f}", fill=INK, font=mono)
    out = os.path.join(HERE, "ONE_LINE_contact_sheet.jpg")
    im.save(out, quality=92)
    print(out)


if __name__ == "__main__":
    main()
