"""Two-row strip, P2 over P3, of chosen frames: python3 strip.py OUT f1,f2,... [w]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, fl = sys.argv[1], [int(x) for x in sys.argv[2].split(",")]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 216
h = w * 16 // 9
B = "/home/user/superbike_project/one_line/stage7/iteration_03/"
fnt = ImageFont.truetype("/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf", max(12, w // 14))
S = Image.new("RGB", (w * len(fl), 2 * h + 4), (238, 236, 230))
for i, f in enumerate(fl):
    for r, d in enumerate(("phase2_footage/frames/film_p2", "phase3_camera/frames/film_p3")):
        p = os.path.join(B, d, f"{f:05d}.png")
        if os.path.exists(p):
            im = Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS)
            ImageDraw.Draw(im).text((4, 4), f"{'P2' if r == 0 else 'P3'} {f / 30:.2f}", fill=(225, 6, 60), font=fnt)
            S.paste(im, (i * w, r * (h + 4)))
S.save(out, quality=90)
