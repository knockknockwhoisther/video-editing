"""Line-21 (CEA-608-style) caption renderer: 32-column x 15-row grid, aliased bitmap glyphs (rendered without
anti-aliasing at broadcast cell size, then scaled up with nearest-neighbour), solid black cell boxes."""
import numpy as np, functools
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080
COLS, ROWS = 32, 15
CW, CH = 48, 58                                    # cell size at 1080p (safe area 1536 x 870)
X0, Y0 = (W - COLS * CW) // 2, (H - ROWS * CH) // 2
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
@functools.lru_cache(maxsize=512)
def glyph(ch):
    f = ImageFont.truetype(FONT, 15); im = Image.new('1', (12, 15), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((1, -2), ch, font=f, fill=1)
    g = np.asarray(im, np.float32); return np.kron(g, np.ones((4, 4), np.float32))[:CH - 2, :CW]   # 48 x 58
def cell_xy(col, row): return X0 + col * CW, Y0 + row * CH
def draw_line(img, text, row, col=None, col_fg=(1, 1, 1), box_alpha=1.0, chars=None, x_off=0, y_off=0):
    """text on one caption row; centred if col is None; chars limits visible characters (paint-on)."""
    n = len(text) if chars is None else max(0, min(len(text), int(chars)))
    c0 = (COLS - len(text)) // 2 if col is None else col
    for i, ch in enumerate(text[:n]):
        x, y = cell_xy(c0 + i, row); x += int(x_off); y += int(y_off)
        if not (0 <= x < W - CW and 0 <= y < H - CH): continue
        img[y:y + CH, x:x + CW] *= (1 - box_alpha)
        g = glyph(ch)[..., None]; img[y + 2:y + CH, x:x + CW] = img[y + 2:y + CH, x:x + CW] * (1 - g) + np.asarray(col_fg) * g
    return img
