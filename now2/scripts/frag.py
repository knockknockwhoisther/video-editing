"""frag: an image as thousands of physical cards. Cell (i, j) of size CS covers screen pixels; it is rendered as a
flat card of CS x CS texels in 3D through r3, so cards occlude, turn, catch the light and cast shadows.
A card's texels are fetched per frame from a source function: (cell centres, per-cell time) -> textures.
The 'screen camera' (eye at (W/2, H/2, -F), f=F) reproduces the flat image exactly when every card is at rest."""
import numpy as np, cv2, math, functools
import r3, core as C
W, H = 1920, 1080; F = 2200.0
class Cards:
    def __init__(s, cs=16):
        s.cs = cs; s.nx, s.ny = W // cs, int(math.ceil(H / cs)); s.n = s.nx * s.ny
        j, i = np.meshgrid(np.arange(s.nx), np.arange(s.ny)); s.cx = ((j + 0.5) * cs).ravel().astype(np.float32); s.cy = ((i + 0.5) * cs).ravel().astype(np.float32)
        o = np.arange(cs, dtype=np.float32) - cs / 2 + 0.5; ox, oy = np.meshgrid(o, o); s.ox, s.oy = ox.ravel(), oy.ravel()   # texel offsets
    def tex_from_image(s, img):
        """(ny*cs, nx*cs) image -> per-card texels (n, cs*cs, 3)"""
        cs = s.cs; im = np.zeros((s.ny * cs, s.nx * cs, 3), np.float32); im[:min(H, s.ny * cs)] = img[:s.ny * cs, :s.nx * cs]
        return im.reshape(s.ny, cs, s.nx, cs, 3).transpose(0, 2, 1, 3, 4).reshape(s.n, cs * cs, 3)
    def points(s, pos, rot, scale, tex, sel=None):
        """pos (n,3) card centres in world (screen px, z depth), rot (n,3) axis-angle, scale (n,), tex (n, cs*cs, 3)"""
        if sel is not None: pos, rot, scale, tex = pos[sel], rot[sel], scale[sel], tex[sel]
        n = len(pos); th = np.linalg.norm(rot, axis=1, keepdims=True) + 1e-9; k = rot / th; th = th[:, 0]
        # Rodrigues on the two local axes (x and y of the card)
        def rotv(v):
            c, sn = np.cos(th)[:, None], np.sin(th)[:, None]; return v * c + np.cross(k, v) * sn + k * (k * v).sum(1, keepdims=True) * (1 - c)
        ex = rotv(np.tile([1.0, 0, 0], (n, 1))); ey = rotv(np.tile([0, 1.0, 0], (n, 1)))
        P = pos[:, None, :] + (ex[:, None, :] * s.ox[None, :, None] + ey[:, None, :] * s.oy[None, :, None]) * scale[:, None, None]
        return P.reshape(-1, 3).astype(np.float32), tex.reshape(-1, 3), np.repeat(scale, s.cs * s.cs)
def screen_cam(): return r3.Cam((W / 2, H / 2, -F), (W / 2, H / 2, 0), F, up=(0, -1, 0))
def anamorphic(cards, eye, depth):
    """card positions that line up into the flat image when seen from `eye` (screen-cam orientation): each card is
    slid along its own viewing ray to `depth` (per card) and scaled so its projected size is unchanged."""
    e = np.asarray(eye, np.float32); tgt = np.stack([cards.cx, cards.cy, np.zeros(cards.n, np.float32)], 1)
    d = tgt - e; d0 = np.linalg.norm(d, axis=1, keepdims=True); u = d / d0
    pos = e + u * depth[:, None]; scale = (depth / d0[:, 0]).astype(np.float32)
    return pos.astype(np.float32), scale
