"""Rotoscope masks for the four count-in freeze frames: GrabCut seeded by hand-placed rectangles
(coordinates picked from full-res inspection, 1920x1080 space), refined, saved at 4K as PNG.
Also builds inpainted clean plates (subject removed) for the 2.5D parallax push."""
import cv2, numpy as np, os
R='/home/user/video-editing/fpv_stress_test'; os.makedirs(R+'/assets/roto',exist_ok=True)
JOBS={184:(380,160,1720,580), 540:(590,640,780,880), 64:(700,225,1215,540)}
sheet=[]
for f,(x0,y0,x1,y1) in JOBS.items():
    im=cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'); m=np.zeros(im.shape[:2],np.uint8)
    bg=np.zeros((1,65),np.float64); fg=np.zeros((1,65),np.float64)
    cv2.grabCut(im,m,(x0,y0,x1-x0,y1-y0),bg,fg,6,cv2.GC_INIT_WITH_RECT)
    mask=np.where((m==1)|(m==3),255,0).astype(np.uint8)
    # keep largest components, close holes
    mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(mask); keep=np.zeros_like(mask)
    for k in np.argsort(-st[1:,4])[:2]+1:
        if st[k,4]>0.05*st[1:,4].max(): keep[lab==k]=255
    m4=cv2.resize(keep,(3840,2160),interpolation=cv2.INTER_LINEAR); m4=cv2.GaussianBlur(m4,(0,0),2.5)
    cv2.imwrite(f'{R}/assets/roto/mask_f{f:05d}.png',m4)
    # clean plate at 1/4 res, upsample
    small=cv2.resize(im,(960,540)); sm=cv2.resize(cv2.dilate(keep,np.ones((41,41),np.uint8)),(960,540))
    cp=cv2.inpaint(small,sm,9,cv2.INPAINT_TELEA)
    cv2.imwrite(f'{R}/assets/roto/plate_f{f:05d}.png',cv2.resize(cp,(3840,2160),interpolation=cv2.INTER_CUBIC))
    vis=im.copy(); vis[keep==0]=(vis[keep==0]*0.25).astype(np.uint8); cv2.rectangle(vis,(x0,y0),(x1,y1),(0,0,255),2)
    sheet.append(np.hstack([cv2.resize(vis,(960,540)),cp]))
cv2.imwrite(R+'/analysis/roto_check.jpg',np.vstack(sheet))
