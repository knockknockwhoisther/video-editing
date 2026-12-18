"""Review sheet: decode a rendered mp4 and tile every Kth frame (labelled with film frame + time)."""
import sys, cv2, numpy as np
mp4, out, step = sys.argv[1], sys.argv[2], int(sys.argv[3]); first = int(sys.argv[4]) if len(sys.argv) > 4 else 0
cols = int(sys.argv[5]) if len(sys.argv) > 5 else 8; a = int(sys.argv[6]) if len(sys.argv) > 6 else 0; b = int(sys.argv[7]) if len(sys.argv) > 7 else 10**9
cap = cv2.VideoCapture(mp4); i = 0; tiles = []
while True:
    ok, f = cap.read()
    if not ok: break
    n = first + i
    if a <= n <= b and (n - a) % step == 0:
        t = cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA)
        cv2.rectangle(t, (0, 0), (110, 16), (0, 0, 0), -1)
        cv2.putText(t, f'{n} {n * 1001 / 24000:.2f}', (3, 12), 0, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(t)
    i += 1
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[r:r + cols]) for r in range(0, len(tiles), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(len(tiles), 'tiles')
