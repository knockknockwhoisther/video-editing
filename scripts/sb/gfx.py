"""Vector-ish graphics: anti-aliased shapes, typography masks, the logo kit, tracking marks."""
import os, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from .core import ROOT, RED

FONTS = os.path.join(ROOT, "graphics", "fonts")
ANTON = os.path.join(FONTS, "Anton-Regular.ttf")
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf"
if not os.path.exists(MONO):
    import glob
    c = glob.glob("/usr/share/fonts/**/JetBrainsMono*Medium*.ttf", recursive=True) or \
        glob.glob("/usr/share/fonts/**/JetBrainsMono*.ttf", recursive=True)
    MONO = c[0]
SLANT = 62.2  # degrees from horizontal, measured from the logo's checker shards
SS = 3        # supersampling for anti-aliased masks


def poly_mask(w, h, pts):
    """Anti-aliased polygon mask (float 0..1)."""
    m = np.zeros((h * SS, w * SS), np.uint8)
    p = (np.asarray(pts, np.float64) * SS).round().astype(np.int32)
    cv2.fillPoly(m, [p], 255, lineType=cv2.LINE_8)
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def shard_pts(cx, cy, width, height, slant=SLANT):
    """Parallelogram centred on (cx, cy): horizontal top/bottom edges, sides at `slant` degrees."""
    off = height / 2 / np.tan(np.radians(slant))
    return [(cx - width / 2 + off, cy - height / 2), (cx + width / 2 + off, cy - height / 2),
            (cx + width / 2 - off, cy + height / 2), (cx - width / 2 - off, cy + height / 2)]


@functools.lru_cache(maxsize=256)
def text_mask(text, size, font="anton", tracking=0.0):
    """Tight float mask of `text` at pixel `size`, with letter tracking (fraction of size)."""
    fpath = ANTON if font == "anton" else MONO
    f = ImageFont.truetype(fpath, int(size * SS))
    # measure per glyph for tracking
    widths = [f.getlength(ch) for ch in text]
    tw = int(sum(widths) + tracking * size * SS * max(0, len(text) - 1)) + 4 * SS
    asc, desc = f.getmetrics()
    img = Image.new("L", (max(tw, 1), asc + desc + 4 * SS), 0)
    d = ImageDraw.Draw(img)
    x = 2 * SS
    for ch, wch in zip(text, widths):
        d.text((x, 2 * SS), ch, font=f, fill=255)
        x += wch + tracking * size * SS
    arr = np.asarray(img)
    ys, xs = np.where(arr > 0)
    if len(xs) == 0:
        return np.zeros((1, 1), np.float32)
    arr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = arr.shape
    out = cv2.resize(arr, (max(1, w // SS), max(1, h // SS)), interpolation=cv2.INTER_AREA)
    return out.astype(np.float32) / 255


def place_mask(canvas_hw, mask, x, y, scale=1.0, angle=0.0, anchor=(0.5, 0.5)):
    """Return a full-canvas mask with `mask` scaled/rotated so that its anchor sits at (x, y)."""
    H_, W_ = canvas_hw
    h, w = mask.shape
    M = cv2.getRotationMatrix2D((anchor[0] * w, anchor[1] * h), angle, scale)
    M[0, 2] += x - anchor[0] * w
    M[1, 2] += y - anchor[1] * h
    return cv2.warpAffine(mask, M, (W_, H_), flags=cv2.INTER_LINEAR, borderValue=0)


def fill(canvas, mask, color, opacity=1.0):
    a = (mask * opacity)[..., None]
    canvas[:] = canvas * (1 - a) + np.asarray(color, np.float32) * a
    return canvas


def line_mask(hw, p0, p1, width):
    H_, W_ = hw
    m = np.zeros((H_ * SS, W_ * SS), np.uint8)
    cv2.line(m, tuple(int(v * SS) for v in p0), tuple(int(v * SS) for v in p1), 255, max(1, int(width * SS)),
             lineType=cv2.LINE_AA)
    return cv2.resize(m, (W_, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def ring_mask(hw, c, r, width, start=0, end=360):
    H_, W_ = hw
    m = np.zeros((H_ * SS, W_ * SS), np.uint8)
    cv2.ellipse(m, (int(c[0] * SS), int(c[1] * SS)), (int(r * SS), int(r * SS)), 0, start, end, 255,
                max(1, int(width * SS)), lineType=cv2.LINE_AA)
    return cv2.resize(m, (W_, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def brackets_mask(hw, x0, y0, x1, y1, arm, width):
    """Four corner brackets (viewfinder / tracking marks)."""
    H_, W_ = hw
    m = np.zeros((H_ * SS, W_ * SS), np.uint8)
    s = SS
    pts = [((x0, y0), (x0 + arm, y0)), ((x0, y0), (x0, y0 + arm)), ((x1, y0), (x1 - arm, y0)), ((x1, y0), (x1, y0 + arm)),
           ((x0, y1), (x0 + arm, y1)), ((x0, y1), (x0, y1 - arm)), ((x1, y1), (x1 - arm, y1)), ((x1, y1), (x1, y1 - arm))]
    for a, b in pts:
        cv2.line(m, (int(a[0] * s), int(a[1] * s)), (int(b[0] * s), int(b[1] * s)), 255, max(1, int(width * s)),
                 lineType=cv2.LINE_AA)
    return cv2.resize(m, (W_, H_), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


# ---------------------------------------------------------------- logo kit
@functools.lru_cache(maxsize=1)
def logo_parts():
    """Split the supplied logo into its four black shards (A, B, C = checker parallelograms,
    D = curved flag tail) and the red wordmark W. Returns hi-res (x4) smooth masks in a common
    frame plus the bounding box. Edges are rebuilt by upscaling the anti-aliased mask and
    re-thresholding through a narrow smoothstep (removes JPEG fringe)."""
    im = cv2.imread(os.path.join(ROOT, "source", "logo", "logo_original.jpg"))
    b, g, r = [im[..., i].astype(np.float32) for i in range(3)]
    gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    redness = np.clip((r - (g + b) / 2 - 40) / 80, 0, 1)
    dark = np.clip((170 - gray) / 120, 0, 1) * (1 - redness)
    K = 4

    def smooth(m):
        up = cv2.resize(m, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
        up = cv2.GaussianBlur(up, (0, 0), 1.6)
        return np.clip((up - 0.5) / 0.12 + 0.5, 0, 1).astype(np.float32)

    darkS, redS = smooth(dark), smooth(redness)
    hard = (dark > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard, 8)
    comps = sorted(range(1, n), key=lambda i: -st[i][4])[:2]
    left = min(comps, key=lambda i: st[i][0]); right = max(comps, key=lambda i: st[i][0])
    polys = {  # split polygons for the zig-zag (source px), slightly generous, cut on shared corners
        "A": [(110, 185), (300, 185), (204, 341.5), (30, 341.5)],
        "B": [(170, 341.5), (330, 341.5), (262, 457.5), (110, 457.5)],
        "C": [(240, 457.5), (345, 457.5), (295, 560), (190, 560)],
    }
    leftS = smooth((lab == left).astype(np.float32)); rightS = smooth((lab == right).astype(np.float32))
    parts = {}
    hh, ww = darkS.shape
    for k, p in polys.items():
        pm = np.zeros((hh, ww), np.uint8)
        cv2.fillPoly(pm, [(np.array(p) * K).astype(np.int32)], 1)
        parts[k] = darkS * leftS.clip(0, 1) * pm
    parts["D"] = darkS * rightS
    parts["W"] = redS
    allm = np.maximum.reduce(list(parts.values()))
    ys, xs = np.where(allm > 0.05)
    bbox = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    x0, y0, x1, y1 = bbox
    parts = {k: v[y0:y1, x0:x1] for k, v in parts.items()}
    return parts


def logo_layer(width, parts=("A", "B", "C", "D", "W")):
    """Dict of masks scaled to a logo of the given pixel width."""
    P = logo_parts()
    h0, w0 = P["W"].shape
    s = width / w0
    return {k: cv2.resize(P[k], (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_AREA) for k in parts}


def corner_logo(width):
    """Small white+red mark for the persistent corner watermark."""
    L = logo_layer(width)
    h, w = L["W"].shape
    rgb = np.zeros((h, w, 3), np.float32)
    shards = np.maximum.reduce([L[k] for k in "ABCD"])
    rgb += shards[..., None] * 1.0
    rgb = rgb * (1 - L["W"][..., None]) + RED * L["W"][..., None]
    alpha = np.maximum(shards, L["W"])
    return rgb, alpha
