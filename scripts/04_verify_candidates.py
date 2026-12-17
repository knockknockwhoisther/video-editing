"""Render in/mid/out frames of each candidate shot so source timestamps are verified visually."""
import subprocess, sys, numpy as np, cv2
SRC = "source/footage/superbike_footage_640x268.mp4"
C = [l.split("|") for l in open(sys.argv[1]).read().strip().splitlines()]
cap = cv2.VideoCapture(SRC)
rows = []
for name, a, b in C:
    a, b = float(a), float(b)
    tiles = []
    for t in (a, (a + b) / 2, b - 0.04):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        f = cv2.resize(f, (320, 134))
        lab = f"{name} {t:.2f}"
        cv2.rectangle(f, (0, 0), (len(lab) * 8 + 6, 17), (0, 0, 0), -1)
        cv2.putText(f, lab, (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 255, 255), 1, cv2.LINE_AA)
        tiles.append(f)
    rows.append(np.hstack(tiles))
half = (len(rows) + 1) // 2
L, R = rows[:half], rows[half:] + [np.zeros_like(rows[0])] * (half - len(rows[half:]))
grid = np.hstack([np.vstack(L), np.full((134 * half, 8, 3), 255, np.uint8), np.vstack(R)])
cv2.imwrite(sys.argv[2], grid, [cv2.IMWRITE_JPEG_QUALITY, 88])
