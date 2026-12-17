"""Stage 6 QA on a rendered film: python3 film/qa5.py stage5/review/x.mp4 name
1. strip: every 0.4 s of the film (63 frames) on one sheet, reel time under each;
2. jump scan: mean absolute difference of every consecutive frame pair (all 750), with the sequence
   boundaries marked; prints the top outliers so every spike can be checked against an intended event;
3. spec: ffprobe of the file."""
import os, sys, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "_lib")); sys.path.insert(0, HERE)
import tl  # noqa: E402

mp4, name = sys.argv[1], sys.argv[2]
OUT = os.path.join(ROOT, "stage5", "qa")
os.makedirs(OUT, exist_ok=True)
W, H = 180, 320


def frames(w, h):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", mp4, "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, h, w, 3)


fr = frames(W, H)
n = len(fr)
# strip
ts = np.arange(0, 25.0, 0.4)
cols = 9
rows = int(np.ceil(len(ts) / cols))
sheet = Image.new("RGB", (cols * (W + 6) + 6, rows * (H + 26) + 6), (238, 236, 230))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(ts):
    k = min(n - 1, int(round(t * 30)))
    x, y = 6 + (i % cols) * (W + 6), 6 + (i // cols) * (H + 26)
    sheet.paste(Image.fromarray(fr[k]), (x, y))
    sid = [s[0] for s in tl.SEQS if s[2] <= t < s[3]][0]
    d.text((x, y + H + 4), f"{t:5.1f}  {sid}", fill=(20, 20, 20))
sheet.save(os.path.join(OUT, f"{name}_strip.jpg"), quality=88)
# jump scan
f = fr.astype(np.float32)
diff = np.abs(f[1:] - f[:-1]).mean(axis=(1, 2, 3))
med = np.convolve(diff, np.ones(9) / 9, "same")
ratio = diff / (med + 1.0)
plot = Image.new("RGB", (1500, 360), (238, 236, 230))
d = ImageDraw.Draw(plot)
mx = diff.max()
for i, v in enumerate(diff):
    x = 30 + i * 1440 / len(diff)
    d.line([(x, 330), (x, 330 - 300 * v / mx)], fill=(20, 20, 20))
for s in tl.SEQS:
    x = 30 + s[2] * 30 * 1440 / len(diff)
    d.line([(x, 20), (x, 330)], fill=(225, 6, 60))
    d.text((x + 3, 22), s[0], fill=(225, 6, 60))
plot.save(os.path.join(OUT, f"{name}_jumps.png"))
top = np.argsort(-ratio)[:12]
print("frames", n)
print("top frame-to-frame spikes (frame k -> k+1, reel s, diff, ratio to local median):")
for k in sorted(top):
    print(f"  {k:4d} {k / 30:6.3f}s  {diff[k]:6.2f}  x{ratio[k]:.2f}")
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4],
                                 capture_output=True, check=True).stdout)
for s in info["streams"]:
    keys = ["codec_name", "profile", "width", "height", "r_frame_rate", "nb_frames", "duration", "bit_rate", "pix_fmt",
            "sample_rate", "channels"]
    print(s["codec_type"], {k: s.get(k) for k in keys if k in s})
print("format", {k: info["format"].get(k) for k in ("duration", "bit_rate", "size")})
