"""Resumable frame renderer (Stage 7 / It2C).  Survives container restarts: every frame is written to disk as a PNG
and frames already on disk are skipped, so a killed render is resumed by running the same command again.

  python3 stage7/render_frames.py frames CODE NAME T0 T1 --scale 0.5 --worker J/N [--iter DIR]
      CODE = film7 (current) | film7_it2b (frozen Iteration 2B).  Worker J of N renders frames f with f % N == J.
  python3 stage7/render_frames.py encode NAME T0 T1 --scale 0.5 [--iter DIR] [--wav PATH] [--crf 17]
      -> DIR/renders/NAME.mp4 (frames + the mix, cut to T0..T1)
  python3 stage7/render_frames.py status NAME T0 T1 [--iter DIR]"""
import os, sys, subprocess, time
A = sys.argv[1:]
cmd = A[0]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS = 30


def opt(k, d=None):
    return A[A.index(k) + 1] if k in A else d


it = opt("--iter", "iteration_02c_precision")
IT = os.path.join(HERE, it)


def fdir(name):
    return os.path.join(IT, "frames", name)


if cmd == "frames":
    code, name, t0, t1 = A[1], A[2], float(A[3]), float(A[4])
    scale = opt("--scale", "0.5")
    j, n = (int(x) for x in opt("--worker", "0/1").split("/"))
    sys.argv = ["run7", "--scale", scale, "--iter", it]
    sys.path.insert(0, os.path.join(ROOT, code))
    import numpy as np, cv2  # noqa: E402
    import run7  # noqa: E402
    from sb.core import grain  # noqa: E402
    out = fdir(name); os.makedirs(out, exist_ok=True)
    f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    st = time.time(); done = 0
    for f in range(f0, f1):
        if f % n != j:
            continue
        p = os.path.join(out, f"{f:05d}.png")
        if os.path.exists(p):
            continue
        img = run7.film_frame(f / FPS)
        img = grain(np.clip(img, 0, 1)[..., :3], 0.02, seed=f, scale=float(scale))
        u8 = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        tmp = p + ".tmp.png"
        cv2.imwrite(tmp, cv2.cvtColor(u8, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 2])
        os.replace(tmp, p)
        done += 1
        if done % 10 == 0:
            print(f"{name} w{j}/{n}: {done} frames, {(time.time() - st) / done:.1f} s/frame, at f {f}", flush=True)
    print(f"{name} w{j}/{n} finished: {done} new frames in {time.time() - st:.0f}s", flush=True)

elif cmd == "status":
    name, t0, t1 = A[1], float(A[2]), float(A[3])
    f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    have = sum(os.path.exists(os.path.join(fdir(name), f"{f:05d}.png")) for f in range(f0, f1))
    print(f"{name}: {have}/{f1 - f0}")

elif cmd == "encode":
    name, t0, t1 = A[1], float(A[2]), float(A[3])
    f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    missing = [f for f in range(f0, f1) if not os.path.exists(os.path.join(fdir(name), f"{f:05d}.png"))]
    if missing:
        sys.exit(f"{name}: {len(missing)} frames missing, first {missing[0]}")
    wav = opt("--wav", os.path.join(ROOT, "stage5", "one_line_mix.wav"))
    crf = opt("--crf", "17")
    rd = os.path.join(IT, "renders"); os.makedirs(rd, exist_ok=True)
    out = os.path.join(rd, f"{name}.mp4")
    c = ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-start_number", str(f0), "-i",
         os.path.join(fdir(name), "%05d.png")]
    if wav != "none":
        c += ["-ss", f"{f0 / FPS:.4f}", "-t", f"{(f1 - f0) / FPS:.4f}", "-i", wav]
    c += ["-map", "0:v"] + (["-map", "1:a"] if wav != "none" else []) + ["-frames:v", str(f1 - f0)]
    c += ["-c:v", "libx264", "-preset", "slow", "-crf", crf, "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS)]
    if wav != "none":
        c += ["-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest"]
    c += ["-movflags", "+faststart", out]
    subprocess.run(c, check=True)
    print(out)
