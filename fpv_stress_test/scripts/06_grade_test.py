"""Grade test: before/after for representative frames (half-res)."""
import zcore as Z, numpy as np, cv2, time
ids=[184,540,330,64,800,900,1200,500]
rows=[]
for i in ids:
    a=Z.src(i); t=time.time(); b=Z.finish(Z.grade(a),i); dt=time.time()-t
    s=lambda x: cv2.resize(Z.to8(x),(640,360))
    rows.append(np.hstack([s(a),s(b)]))
print('grade+finish s/frame at',Z.W,dt)
g=np.vstack(rows); cv2.imwrite(Z.ROOT+'/analysis/grade_test_v2.jpg',cv2.cvtColor(g,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
