"""v2 roto for freeze frames: GrabCut with colour hints (bright low-saturation smoke/sky/spray -> probable
background), mask-mode refinement. No clean plates: the 2.5D push scales the cut-out faster than the full
background frame around the subject centre, so the subject always covers its own silhouette (no holes)."""
import cv2, numpy as np
R='/home/user/video-editing/fpv_stress_test'
JOBS={184:(380,170,1720,580), 540:(640,440,900,700), 64:(700,230,1215,540)}
sheet=[]
for f,(x0,y0,x1,y1) in JOBS.items():
    im=cv2.imread(f'{R}/cache/src1k/f{f:05d}.jpg'); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)
    m=np.full(im.shape[:2],cv2.GC_BGD,np.uint8); m[y0:y1,x0:x1]=cv2.GC_PR_FGD
    smoke=(hsv[...,1]<45)&(hsv[...,2]>140); m[(m==cv2.GC_PR_FGD)&smoke]=cv2.GC_PR_BGD
    bg=np.zeros((1,65)); fg=np.zeros((1,65))
    cv2.grabCut(im,m,None,bg,fg,8,cv2.GC_INIT_WITH_MASK)
    mask=np.where((m==1)|(m==3),255,0).astype(np.uint8)
    mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(mask); keep=np.zeros_like(mask)
    big=st[1:,4].max()
    for k in range(1,n):
        if st[k,4]>0.08*big: keep[lab==k]=255
    m4=cv2.GaussianBlur(cv2.resize(keep,(3840,2160),interpolation=cv2.INTER_LINEAR),(0,0),3)
    cv2.imwrite(f'{R}/assets/roto/mask_f{f:05d}.png',m4)
    ys,xs=np.nonzero(keep); print(f, 'centroid@4k',xs.mean()*2,ys.mean()*2,'area',len(xs))
    vis=im.copy(); vis[keep==0]=(vis[keep==0]*0.2).astype(np.uint8)
    sheet.append(cv2.resize(vis,(960,540)))
cv2.imwrite(R+'/analysis/roto_check_v2.jpg',np.vstack(sheet))
