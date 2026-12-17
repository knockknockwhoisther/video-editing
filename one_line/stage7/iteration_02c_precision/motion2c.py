"""Iteration 2C motion analysis, measured on the actual rendered films (every consecutive frame pair, decoded
sequentially; no seeking): the original final film, Iteration 2B (full 25 s render of the frozen 2B code) and
Iteration 2C.  Dense optical flow (Farneback) at 270x480; magnitudes reported in px/frame at 1080 wide.
Outputs: comparison_frames/motion_curves_2c.png, motion_curves_2c.csv, motion_sections_2c.md.
python3 motion2c.py"""
import os, csv, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
FINAL = os.path.join(os.path.dirname(ROOT), "final", "one_line_superbike_final.mp4")
W, H = 270, 480
FONT = "/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf"
SEAMS = [("DROP", 4.884), ("S3", 7.326), ("PORTAL", 9.768), ("S5", 12.821), ("S6", 17.094), ("S7", 18.926), ("LOCK", 21.978)]
SECTIONS = [("S1 page", 0, 4.884), ("S2 fold+chase", 4.884, 7.326), ("S3 visor", 7.326, 9.768), ("S4 corridor", 9.768, 12.30),
            ("TIME RELIEF", 12.30, 13.70), ("S5 word", 13.70, 17.094), ("S6 counter", 17.094, 18.926),
            ("S7 cut", 18.926, 21.978), ("S8 lock", 21.978, 25.0)]


def video_frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H:
            break
        yield np.frombuffer(b, np.uint8).reshape(H, W)


def dir_frames(d, n=750):
    for f in range(n):
        im = cv2.imread(os.path.join(d, f"{f:05d}.png"), cv2.IMREAD_GRAYSCALE)
        yield cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)


def curve(frames):
    out, prev = [], None
    for g in frames:
        g = cv2.GaussianBlur(g, (3, 3), 0)                 # the film grain is not motion
        if prev is not None:
            f = cv2.calcOpticalFlowFarneback(prev, g, None, 0.5, 4, 21, 3, 5, 1.1, 0)
            m = np.hypot(f[..., 0], f[..., 1]) * (1080.0 / W)
            out.append((float(np.median(m)), float(np.percentile(m, 90))))
        prev = g
    return np.array(out)


def chart(series, out):
    Wc, Hc, L, R, T, B = 2000, 760, 70, 20, 40, 60
    im = Image.new("RGB", (Wc, Hc), (238, 236, 230)); d = ImageDraw.Draw(im)
    ft = ImageFont.truetype(FONT, 18)
    ymax = 160.0
    X = lambda t: L + (Wc - L - R) * t / 25.0
    Y = lambda v: Hc - B - (Hc - T - B) * min(v, ymax) / ymax
    for v in range(0, 161, 20):
        d.line([(L, Y(v)), (Wc - R, Y(v))], fill=(215, 213, 207)); d.text((8, Y(v) - 10), f"{v}", fill=(90, 90, 90), font=ft)
    for a, b_ in [(12.30, 13.70)]:
        d.rectangle([X(a), T, X(b_), Hc - B], fill=(228, 225, 216))
    for lab, t in SEAMS:
        d.line([(X(t), T), (X(t), Hc - B)], fill=(170, 170, 170)); d.text((X(t) + 4, T), lab, fill=(90, 90, 90), font=ft)
    for t in range(0, 26):
        d.text((X(t) - 6, Hc - B + 8), f"{t}", fill=(90, 90, 90), font=ft)
    cols = {"original": (150, 150, 150), "2B": (20, 20, 20), "2C": (225, 6, 60)}
    for k, (name, arr) in enumerate(series):
        v = np.convolve(arr[:, 1], np.ones(3) / 3, "same")
        pts = [(X((i + 1) / 30), Y(x)) for i, x in enumerate(v)]
        d.line(pts, fill=cols[name], width=3 if name == "2C" else 2)
        d.text((Wc - 300, T + 30 + 26 * k), f"— {name}  (p90 flow, px/frame)", fill=cols[name], font=ft)
    d.text((L, Hc - 28), "seconds   ·   shaded: TIME RELIEF ramp", fill=(90, 90, 90), font=ft)
    im.save(out)


def main():
    series = [("original", curve(video_frames(FINAL))),
              ("2B", curve(dir_frames(os.path.join(HERE, "frames", "it2b_full")))),
              ("2C", curve(dir_frames(os.path.join(HERE, "frames", "film2c_full"))))]
    os.makedirs(os.path.join(HERE, "comparison_frames"), exist_ok=True)
    chart(series, os.path.join(HERE, "comparison_frames", "motion_curves_2c.png"))
    n = min(len(a) for _, a in series)
    with open(os.path.join(HERE, "motion_curves_2c.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["t"] + [f"{nm}_{q}" for nm, _ in series for q in ("median", "p90")])
        for i in range(n):
            w.writerow([f"{(i + 1) / 30:.3f}"] + [f"{a[i][j]:.2f}" for _, a in series for j in (0, 1)])
    lines = ["| Section | original mean / max | 2B mean / max | 2C mean / max | 2C frames < 2 px (stillness) |", "|---|---|---|---|---|"]
    for lab, a, b_ in SECTIONS:
        i0, i1 = int(a * 30), min(n, int(b_ * 30))
        cells = []
        for _, arr in series:
            s = arr[i0:i1, 1]
            cells.append(f"{s.mean():.0f} / {s.max():.0f}")
        still = int((series[2][1][i0:i1, 1] < 2.0).sum())
        lines.append(f"| {lab} | " + " | ".join(cells) + f" | {still} |")
    open(os.path.join(HERE, "motion_sections_2c.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
