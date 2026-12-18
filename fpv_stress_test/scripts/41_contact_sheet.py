"""Final contact sheet: one representative frame per shot/section of the final 4K render, labelled."""
import cv2, numpy as np
import zcore as Z
R = Z.ROOT
PICK = [(14, 'open'), (60, 'stabs: notebook page'), (124, 'seven windows'), (140, '५ five — pirouette'), (165, '६ six — pas de deux'),
        (192, '७ seven — tour'), (220, '८ eight — hold'), (234, 'ONE — release'), (270, 'chicane whip'), (320, 'garage'),
        (350, 'tyre smoke'), (385, 'tracked pirouette'), (414, 'ring wipe'), (435, 'tour'), (460, 'marsh'), (505, 'duet page'),
        (545, 'rope from above'), (570, 'rider'), (608, 'white → white'), (640, 'out of the dust'), (690, 'stadium dive'),
        (745, 'the floor'), (785, 'orange whip'), (830, 'circuit trail'), (868, 'hero close'), (895, 'causeway'), (975, 'the stage'), (1015, 'end card')]
tiles = []
for n, lab in PICK:
    im = cv2.resize(cv2.imread(f'{R}/build/FINAL_4K/frames/{n:05d}.png'), (640, 360), interpolation=cv2.INTER_AREA)
    bar = np.full((44, 640, 3), (218, 230, 236), np.uint8)
    cv2.putText(bar, f'{n:04d}  {n / Z.FPS:5.2f}s', (10, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (30, 22, 20), 1, cv2.LINE_AA)
    cv2.putText(bar, lab.encode('ascii', 'ignore').decode().strip(' —'), (200, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (43, 69, 224), 1, cv2.LINE_AA)
    tiles.append(np.vstack([im, bar]))
cols = 4
while len(tiles) % cols: tiles.append(np.full_like(tiles[0], 236))
sheet = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
cv2.imwrite(f'{R}/renders/ZINDAGI_contact_sheet.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 90]); print(sheet.shape)
