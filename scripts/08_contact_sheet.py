"""Contact sheet of the rendered prototypes: N frames grabbed from each mp4 (not re-rendered).
Usage: python3 scripts/08_contact_sheet.py [frames_per_row]"""
import os, sys, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 8
TW, TH = 216, 384
font = ImageFont.truetype(os.path.join(ROOT, "graphics", "fonts", "Anton-Regular.ttf"), 30)
small = ImageFont.truetype(os.path.join(ROOT, "graphics", "fonts", "Oswald.ttf"), 16)
files = sorted(glob.glob(os.path.join(ROOT, "prototypes", "P*.mp4")))
starts = {"P1": 1.000, "P2": 8.547, "P3": 4.884, "P4": 0.0, "P5": 13.431, "P6": 19.536}
rows = []
for f in files:
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                               capture_output=True, text=True).stdout)
    name = os.path.basename(f)[:-4]
    row = Image.new("RGB", (N * (TW + 6) + 6, TH + 64), (14, 14, 14))
    d = ImageDraw.Draw(row)
    d.text((8, 10), name.replace("_", " ").upper(), font=font, fill=(255, 255, 255))
    for i in range(N):
        t = (i + 0.5) * dur / N
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", f, "-frames:v", "1", "-s", f"{TW}x{TH}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (TW, TH), raw)
        x = 6 + i * (TW + 6)
        row.paste(im, (x, 56))
        d.text((x + 4, 58), f"{starts[name[:2]] + t:.2f}s", font=small, fill=(255, 220, 0))
    rows.append(row)
sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), (14, 14, 14))
y = 0
for r in rows:
    sheet.paste(r, (0, y)); y += r.height
out = os.path.join(ROOT, "prototypes", "contact_sheet.jpg")
sheet.save(out, quality=88)
print(out, sheet.size)
