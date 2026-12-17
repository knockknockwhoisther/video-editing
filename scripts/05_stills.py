"""Render single frames at given reel times (preview scale) into a labelled sheet for fast review."""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
from sb import film, render
from sb.core import FPS
times = [float(x) for x in sys.argv[2].split(",")]
scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
ctx = render.Ctx(scale)
tiles = []
for t in times:
    ctx.frame = int(round(t * FPS)); ctx.state = {}
    img = (np.clip(film.frame(ctx.frame / FPS, ctx), 0, 1) * 255).astype(np.uint8)
    img = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    cv2.putText(img, f"{t:.2f}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    tiles.append(img)
cols = min(8, len(tiles))
while len(tiles) % cols:
    tiles.append(np.zeros_like(tiles[0]))
rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
print("ok", sys.argv[1])
