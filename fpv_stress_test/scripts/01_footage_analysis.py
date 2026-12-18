"""Phase 1a: full-frame-by-frame analysis of the source (via 960x540 all-intra proxy).
Outputs analysis/frame_metrics.csv, analysis/shots.json, contact sheets."""
import cv2, numpy as np, json, csv, os
P='proxy/proxy_540_allintra.mp4'; FPS=24000/1001
cap=cv2.VideoCapture(P); rows=[]; prev=None; prevh=None; i=0
os.makedirs('analysis/thumbs',exist_ok=True)
while True:
    ok,f=cap.read()
    if not ok: break
    small=cv2.resize(f,(240,135),interpolation=cv2.INTER_AREA)
    g=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
    hsv=cv2.cvtColor(small,cv2.COLOR_BGR2HSV)
    h=cv2.calcHist([hsv],[0,1],None,[30,16],[0,180,0,256]); h=cv2.normalize(h,h).flatten()
    hd=0 if prevh is None else cv2.compareHist(prevh,h,cv2.HISTCMP_BHATTACHARYYA)
    if prev is not None:
        fl=cv2.calcOpticalFlowFarneback(prev,g,None,0.5,3,15,3,5,1.2,0)
        mag=np.linalg.norm(fl,axis=2); dx=float(np.median(fl[...,0])); dy=float(np.median(fl[...,1]))
        # zoom/divergence estimate
        yy,xx=np.mgrid[0:135,0:240]; cx=xx-120; cy=yy-67.5
        div=float(np.mean((fl[...,0]*cx+fl[...,1]*cy)/(cx**2+cy**2+1)))*100
        rot=float(np.mean((fl[...,1]*cx-fl[...,0]*cy)/(cx**2+cy**2+1)))*100
        m=float(np.mean(mag))
    else: m=dx=dy=div=rot=0.0
    lab=cv2.cvtColor(small,cv2.COLOR_BGR2LAB)
    rows.append(dict(f=i,t=round(i/FPS,3),luma=float(g.mean()),sat=float(hsv[...,1].mean()),
        hue=float(np.median(hsv[...,0])),histdiff=float(hd),flow=m,dx=dx,dy=dy,div=div,rot=rot,
        sharp=float(cv2.Laplacian(g,cv2.CV_64F).var()),b=float(lab[...,2].mean()-128),a=float(lab[...,1].mean()-128)))
    if i%6==0: cv2.imwrite(f'analysis/thumbs/f{i:05d}.jpg',cv2.resize(f,(320,180)))
    prev=g; prevh=h; i+=1
with open('analysis/frame_metrics.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
hd=np.array([r['histdiff'] for r in rows])
# adaptive cut detection: spike relative to local median
cuts=[0]
for k in range(1,len(hd)):
    loc=np.median(hd[max(0,k-6):k+6])
    if hd[k]>0.28 and hd[k]>3*loc+0.08 and k-cuts[-1]>3: cuts.append(k)
print('frames',len(rows),'cuts',len(cuts)-1)
shots=[]
for a,b in zip(cuts,cuts[1:]+[len(rows)]):
    seg=rows[a:b]
    shots.append(dict(start_f=a,end_f=b-1,t0=round(a/FPS,3),t1=round(b/FPS,3),dur=round((b-a)/FPS,3),
        mean_flow=round(float(np.mean([r['flow'] for r in seg])),2),max_flow=round(float(np.max([r['flow'] for r in seg])),2),
        mean_dx=round(float(np.mean([r['dx'] for r in seg])),2),mean_dy=round(float(np.mean([r['dy'] for r in seg])),2),
        mean_div=round(float(np.mean([r['div'] for r in seg])),3),mean_rot=round(float(np.mean([r['rot'] for r in seg])),3),
        luma=round(float(np.mean([r['luma'] for r in seg])),1),sat=round(float(np.mean([r['sat'] for r in seg])),1)))
json.dump(dict(fps=FPS,frames=len(rows),cuts=cuts,shots=shots),open('analysis/shots.json','w'),indent=1)
for s_i,s in enumerate(shots): print(s_i,s)
