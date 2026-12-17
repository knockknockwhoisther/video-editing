"""QC: which cache files hold the hero windows (96 fps interpolated and 24 fps original)."""
import sys, os, hashlib
sys.argv = ["run7", "--scale", "0.25", "--iter", "scratch"]
sys.path.insert(0, "/home/user/superbike_project/one_line/film7")
import run7, cx  # noqa
from sb import core
_d = core._decode
def dec(t0, t1, fps, media=None):
    path, sw, sh, off = (core.SRC, core.SW, core.SH, 0.0) if media is None else media
    tag = f"{t0:.3f}-{t1:.3f}-{fps}" if media is None else f"{t0:.3f}-{t1:.3f}-{fps}-{path}-{sw}x{sh}-{off:.5f}"
    print("DECODE", t0, t1, fps, media, os.path.join(core.CACHE, "src_" + hashlib.md5(tag.encode()).hexdigest()[:12] + ".npy"), flush=True)
    return _d(t0, t1, fps, media)
core._decode = dec
for w in ((488.0, 490.6), (488.0, 491.75)):
    for sm in (True, False):
        cx.src_u8(w[0], w[1], 489.0, sm)
