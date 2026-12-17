"""Iteration 2C comparison tool: side-by-side videos (and still rows) from frame folders or mp4 sources.
python3 cmp2c.py vid OUT T0 T1 LABEL=SRC [LABEL=SRC ...] [--wav W] [--w 360]
   SRC: a frames folder name under frames/ (numbered by reel frame) or an .mp4 path (+@OFFSET: its reel start).
python3 cmp2c.py rows OUT.jpg t1,t2,.. LABEL=SRC ...      one row per time, one column per source."""
import os, sys, subprocess, io
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "frames")
FONT = "/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf"


def src_input(src, t0, t1):
    if src.endswith(".mp4") or "@" in src:
        path, off = (src.split("@") + ["0"])[:2]
        return ["-ss", f"{t0 - float(off):.4f}", "-t", f"{t1 - t0:.4f}", "-i", path]
    f0 = round(t0 * 30)
    return ["-framerate", "30", "-start_number", str(f0), "-t", f"{t1 - t0:.4f}", "-i", os.path.join(FR, src, "%05d.png")]


def vid(out, t0, t1, cols, wav=None, w=360):
    ins, fc = [], []
    for i, (lab, src) in enumerate(cols):
        ins += src_input(src, t0, t1)
        lab = lab.replace(":", "\\:")
        fc.append(f"[{i}:v]scale={w}:{(w * 16 // 9) // 2 * 2},setsar=1,drawtext=fontfile={FONT}:fontsize=15:fontcolor=0xE1063C:"
                  f"box=1:boxcolor=0xEEECE6@0.92:boxborderw=6:x=10:y=10:text='{lab}'[v{i}]")
    n = len(cols)
    fc.append("".join(f"[v{i}]" for i in range(n)) + f"hstack=inputs={n}[v]" if n > 1 else "[v0]null[v]")
    cmd = ["ffmpeg", "-v", "error", "-y"] + ins
    maps = ["-map", "[v]"]
    if wav:
        cmd += ["-ss", f"{t0:.4f}", "-t", f"{t1 - t0:.4f}", "-i", wav]
        maps += ["-map", f"{n}:a", "-c:a", "aac", "-b:a", "256k"]
    subprocess.run(cmd + ["-filter_complex", ";".join(fc)] + maps + ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                   "-r", "30", "-shortest", out], check=True)
    print(out)


def frame_of(src, t, w):
    if src.endswith(".mp4") or "@" in src:
        path, off = (src.split("@") + ["0"])[:2]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t - float(off):.4f}", "-i", path, "-frames:v", "1",
                              "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
        im = Image.open(io.BytesIO(raw)).convert("RGB")
    else:
        im = Image.open(os.path.join(FR, src, f"{round(t * 30):05d}.png")).convert("RGB")
    return im.resize((w, w * 16 // 9), Image.LANCZOS)


def rows(out, ts, cols, w=300):
    ft = ImageFont.truetype(FONT, 16)
    H = w * 16 // 9
    sheet = Image.new("RGB", (w * len(cols) + 6 * (len(cols) - 1), (H + 6) * len(ts) + 30), (238, 236, 230))
    d = ImageDraw.Draw(sheet)
    for j, (lab, _) in enumerate(cols):
        d.text((j * (w + 6) + 6, 6), lab, fill=(225, 6, 60), font=ft)
    for i, t in enumerate(ts):
        for j, (lab, src) in enumerate(cols):
            try:
                im = frame_of(src, t, w)
            except Exception:
                continue
            sheet.paste(im, (j * (w + 6), 30 + i * (H + 6)))
            d.text((j * (w + 6) + 6, 30 + i * (H + 6) + 4), f"{t:.2f}", fill=(240, 200, 40), font=ft)
    sheet.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    a = sys.argv[1:]
    wav = a[a.index("--wav") + 1] if "--wav" in a else None
    w = int(a[a.index("--w") + 1]) if "--w" in a else 360
    a = [x for i, x in enumerate(a) if x not in ("--wav", "--w") and (i == 0 or a[i - 1] not in ("--wav", "--w"))]
    if a[0] == "vid":
        vid(a[1], float(a[2]), float(a[3]), [tuple(x.split("=", 1)) for x in a[4:]], wav, w)
    else:
        rows(a[1], [float(x) for x in a[2].split(",")], [tuple(x.split("=", 1)) for x in a[3:]], w if "--w" in sys.argv else 300)
