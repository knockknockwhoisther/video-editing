"""Stage 7 runner (film7 = the Stage 5 film code, evolving; film/ and the final film stay untouched).
python3 film7/run7.py stills 1.0,2.0 --out name --iter iteration_01_sophistication [--scale 0.5]
python3 film7/run7.py seg NAME t0 t1 --iter iteration_01_sophistication      -> renders/NAME_revised.mp4 + NAME_compare.mp4
python3 film7/run7.py pairs NAME t1,t2,... --iter ...                          -> comparison_frames/NAME_pairs.jpg"""
import os, sys, subprocess
args = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJ = os.path.dirname(ROOT)
scale = args[args.index("--scale") + 1] if "--scale" in args else "0.5"
os.environ["CX_SCALE"] = scale
# Phase 2: footage comes from the media registry (one_line/media/registry.json); OL_MEDIA_REGISTRY=off renders with the
# original 640x268 file exactly as Iteration 2C did.
os.environ.setdefault("OL_MEDIA_REGISTRY", os.path.join(ROOT, "media", "registry.json"))
sys.path.insert(0, os.path.join(ROOT, "_lib")); sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "stage7", "lib7")); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PROJ, "scripts"))
import numpy as np  # noqa: E402
import ol, cx  # noqa: E402
import tl  # noqa: E402

FINAL = os.path.join(PROJ, "final", "one_line_superbike_final.mp4")
WAV = os.path.join(ROOT, "stage5", "one_line_mix.wav")
FONT = os.path.join(PROJ, "graphics", "fonts", "IBMPlexMono-Medium.ttf")
it_dir = os.path.join(ROOT, "stage7", args[args.index("--iter") + 1]) if "--iter" in args else os.path.join(ROOT, "stage7", "scratch")


def film_frame(t, ctx=None):
    import cine7                                   # It2B: the reel clock can ramp (TIME RELIEF); worlds run on path time
    cine7.SHUTTER_K[0] = cine7.rate(t)
    t = cine7.warp(t)
    if t < tl.PORTAL:
        import paper
        return paper.frame(t)
    if t < tl.SEAM_45:
        import corridor_frame
        return corridor_frame.frame(t)
    if t < tl.SEAM_67:
        import typeworld
        return typeworld.frame(t)
    import mark
    return mark.frame(t)


def seg(name, t0, t1):
    from sb.render import render as sb_render
    rd = os.path.join(it_dir, "renders"); os.makedirs(rd, exist_ok=True)
    rev = os.path.join(rd, f"{name}_revised.mp4")
    sb_render(lambda t, ctx: np.clip(film_frame(t, ctx), 0, 1), t0, t1, cx.S, rev, wav_path=WAV, crf=17, grain_amt=0.02)
    orig = os.path.join(rd, f"{name}_original.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.4f}", "-i", FINAL, "-t", f"{t1 - t0:.4f}", "-vf", "scale=540:960",
                    "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "256k", orig], check=True)
    lab = (f"drawtext=fontfile={FONT}:fontsize=17:fontcolor=0xE1063C:box=1:boxcolor=0xEEECE6@0.92:boxborderw=8:x=14:y=14:text='%s'")
    cmp_ = os.path.join(rd, f"{name}_compare.mp4")
    fc = (f"[0:v]{lab % 'ORIGINAL  final v1'}[a];[1:v]{lab % 'STAGE 7  ITERATION 1'}[b];"
          f"[a][b]hstack=inputs=2,drawtext=fontfile={FONT}:fontsize=15:fontcolor=0x141414:box=1:boxcolor=0xEEECE6@0.92:"
          f"boxborderw=6:x=w-tw-14:y=h-th-14:text='{name}   REEL {t0:.2f} - {t1:.2f} S'[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", orig, "-i", rev, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", cmp_], check=True)
    print(name, rev, cmp_, flush=True)


def pairs(name, ts):
    from PIL import Image, ImageDraw, ImageFont
    rd = os.path.join(it_dir, "renders"); cd = os.path.join(it_dir, "comparison_frames"); os.makedirs(cd, exist_ok=True)
    rev = os.path.join(rd, f"{name}_revised.mp4"); orig = os.path.join(rd, f"{name}_original.mp4")
    t0 = float(args[args.index("--t0") + 1])
    W, H = 360, 640
    f = ImageFont.truetype(FONT, 18)
    sheet = Image.new("RGB", (len(ts) * (2 * W + 30) + 10, H + 60), (238, 236, 230))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(ts):
        for j, src in enumerate((orig, rev)):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t - t0:.4f}", "-i", src, "-frames:v", "1", "-f", "rawvideo",
                                  "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-"], capture_output=True, check=True).stdout
            im = Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3))
            x = 10 + i * (2 * W + 30) + j * W
            sheet.paste(im, (x, 40))
            d.text((x + 6, 12), ("ORIGINAL " if j == 0 else "ITER 1 ") + f"{t:.2f}s", fill=(20, 20, 20) if j == 0 else (225, 6, 60), font=f)
    out = os.path.join(cd, f"{name}_pairs.jpg")
    sheet.save(out, quality=90)
    print(out)


def render_only(name, t0, t1):
    """Render one treatment (env S7V selects it) without comparisons."""
    from sb.render import render as sb_render
    rd = os.path.join(it_dir, "renders"); os.makedirs(rd, exist_ok=True)
    out = os.path.join(rd, f"{name}.mp4")
    sb_render(lambda t, ctx: np.clip(film_frame(t, ctx), 0, 1), t0, t1, cx.S, out, wav_path=WAV, crf=17, grain_amt=0.02)
    print(out, flush=True)


def grid(name, t0, t1, cols):
    """cols: list of (label, path, offset_in_file or None for the final film). Side by side, 360x640 each."""
    rd = os.path.join(it_dir, "renders")
    ins, fc = [], []
    for i, (lab, path, off) in enumerate(cols):
        ss = t0 if off is None else t0 - off
        ins += ["-ss", f"{ss:.4f}", "-t", f"{t1 - t0:.4f}", "-i", path]
        red = "0xE1063C" if i >= 2 else "0x141414"
        lab = lab.replace(":", "\\:")
        fc.append(f"[{i}:v]scale=360:640,setsar=1,drawtext=fontfile={FONT}:fontsize=15:fontcolor={red}:box=1:"
                  f"boxcolor=0xEEECE6@0.92:boxborderw=6:x=10:y=10:text='{lab}'[v{i}]")
    n = len(cols)
    fc.append("".join(f"[v{i}]" for i in range(n)) + f"hstack=inputs={n}[v]")
    out = os.path.join(rd, f"{name}_grid.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-ss", f"{t0:.4f}", "-t", f"{t1 - t0:.4f}", "-i", WAV,
                    "-filter_complex", ";".join(fc), "-map", "[v]", "-map", f"{n}:a", "-c:v", "libx264", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", out], check=True)
    print(out, flush=True)


def grid_frames(name, ts, t0):
    """Still rows from a grid video: one row per time."""
    from PIL import Image
    rd = os.path.join(it_dir, "renders"); cd = os.path.join(it_dir, "comparison_frames"); os.makedirs(cd, exist_ok=True)
    src = os.path.join(rd, f"{name}_grid.mp4")
    rows = []
    for t in ts:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t - t0:.4f}", "-i", src, "-frames:v", "1", "-f", "image2pipe",
                              "-vcodec", "png", "-"], capture_output=True, check=True).stdout
        import io
        rows.append(Image.open(io.BytesIO(raw)).convert("RGB"))
    W = rows[0].width; H = sum(r.height for r in rows) + 8 * (len(rows) - 1)
    sheet = Image.new("RGB", (W, H), (238, 236, 230))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height + 8
    out = os.path.join(cd, f"{name}_frames.jpg"); sheet.save(out, quality=88); print(out)


if __name__ == "__main__":
    cmd = args[0]
    if cmd == "stills":
        ts = [float(x) for x in args[1].split(",")]
        name = args[args.index("--out") + 1] if "--out" in args else "stills"
        d = os.path.join(it_dir, "stills"); os.makedirs(d, exist_ok=True)
        print(cx.stills(film_frame, ts, os.path.join(d, f"{name}.jpg"), cols=6))
    elif cmd == "seg":
        seg(args[1], float(args[2]), float(args[3]))
    elif cmd == "render":
        render_only(args[1], float(args[2]), float(args[3]))
    elif cmd == "pairs":
        pairs(args[1], [float(x) for x in args[2].split(",")])
