"""Per-shot strips (5 frames per shot) and full every-6th-frame sheet, from the proxy."""
import cv2, json, numpy as np
S=json.load(open('analysis/shots.json')); cap=cv2.VideoCapture('proxy/proxy_540_allintra.mp4')
frames=[]
while True:
    ok,f=cap.read()
    if not ok: break
    frames.append(cv2.resize(f,(384,216),interpolation=cv2.INTER_AREA))
def lab(im,t):
    im=im.copy(); cv2.rectangle(im,(0,0),(im.shape[1],20),(0,0,0),-1)
    cv2.putText(im,t,(4,15),cv2.FONT_HERSHEY_SIMPLEX,0.45,(255,255,255),1,cv2.LINE_AA); return im
rows=[]
for i,s in enumerate(S['shots']):
    a,b=s['start_f'],s['end_f']; idx=np.linspace(a,b,6).astype(int)
    rows.append(np.hstack([lab(frames[k],f"S{i:02d} f{k} {k/S['fps']:.2f}s") for k in idx]))
for part in range(0,len(rows),7):
    cv2.imwrite(f'analysis/shot_strips_{part//7}.jpg',np.vstack(rows[part:part+7]),[cv2.IMWRITE_JPEG_QUALITY,85])
# full sheet every 12 frames (0.5s)
tiles=[lab(cv2.resize(frames[k],(256,144)),f"{k} {k/S['fps']:.1f}") for k in range(0,len(frames),12)]
while len(tiles)%10: tiles.append(np.zeros_like(tiles[0]))
grid=np.vstack([np.hstack(tiles[r:r+10]) for r in range(0,len(tiles),10)])
cv2.imwrite('analysis/full_sheet_0.5s.jpg',grid,[cv2.IMWRITE_JPEG_QUALITY,80])
print(grid.shape)
