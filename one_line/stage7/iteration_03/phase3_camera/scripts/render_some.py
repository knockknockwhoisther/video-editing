"""Render chosen reel frames exactly as stage7/render_frames.py does (same grain seed), to OUT/%05d.png.
  python3 render_some.py OUTDIR SCALE f1,f2,...    (OL_MEDIA_REGISTRY in the environment selects the media)"""
import os, sys
out, scale, fl = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
ONE = "/home/user/superbike_project/one_line"
sys.argv = ["run7", "--scale", scale, "--iter", "scratch"]
sys.path.insert(0, os.path.join(ONE, "film7"))
import numpy as np, cv2, time  # noqa
import run7  # noqa
from sb.core import grain  # noqa
os.makedirs(out, exist_ok=True)
for f in fl:
    t0 = time.time()
    img = run7.film_frame(f / 30)
    img = grain(np.clip(img, 0, 1)[..., :3], 0.02, seed=f, scale=float(scale))
    u8 = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(os.path.join(out, f"{f:05d}.png"), cv2.cvtColor(u8, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    print(f, f"{time.time() - t0:.1f}s", os.environ.get("OL_MEDIA_REGISTRY"), flush=True)
