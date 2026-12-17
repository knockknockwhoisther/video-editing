"""Frame loop + encoder. A film is a function frame(t, ctx) -> float RGB (H*s, W*s, 3)."""
import subprocess, time, os
import numpy as np
from .core import W, H, FPS, grain


class Ctx:
    def __init__(self, scale):
        self.s = scale
        self.w, self.h = int(W * scale), int(H * scale)
        self.state = {}

    def px(self, v):
        return v * self.s


def render(frame_fn, t0, t1, scale, out_path, wav_path=None, wav_offset=0.0, crf=18, grain_amt=0.035,
           preset="medium", maxrate=None):
    ctx = Ctx(scale)
    f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ctx.w}x{ctx.h}",
           "-r", str(FPS), "-i", "-"]
    if wav_path:
        cmd += ["-ss", f"{t0 + wav_offset:.4f}", "-t", f"{t1 - t0:.4f}", "-i", wav_path]
    cmd += ["-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p", "-profile:v", "high"]
    if maxrate:
        cmd += ["-maxrate", maxrate, "-bufsize", str(int(maxrate[:-1]) * 2) + "M"]
    if wav_path:
        cmd += ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest"]
    cmd += ["-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    st = time.time()
    for f in range(f0, f1):
        t = f / FPS
        ctx.frame = f
        img = frame_fn(t, ctx)
        if grain_amt:
            img = grain(img, grain_amt, seed=f, scale=scale)
        p.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print(f"rendered {out_path}: {f1 - f0} frames in {time.time() - st:.1f}s", flush=True)
    return out_path
