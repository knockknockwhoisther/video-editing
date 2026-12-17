"""Shot inventory of the source footage.

For every shot: start/end, duration, camera/subject motion (optical flow), subject size and
horizontal position (detail map), brightness, saturation. Writes JSON + a labelled contact sheet.

usage: 03_footage_inventory.py FOOTAGE OUT_JSON SHEET_PREFIX
"""
import subprocess, sys, json, numpy as np, cv2

src, out_json, sheet_prefix = sys.argv[1:4]
PW, PH = 192, 80          # analysis proxy (source is 640x268 -> 2.39:1)
FPS = 24

# ---- pass 1: per-frame difference for cut detection (full frame rate)
proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={PW}:{PH}", "-f", "rawvideo",
                         "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
prev = None; prevh = None
pix, hd, luma, sat = [], [], [], []
while True:
    buf = proc.stdout.read(PW * PH * 3)
    if len(buf) < PW * PH * 3:
        break
    f = np.frombuffer(buf, np.uint8).reshape(PH, PW, 3)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]).ravel()
    h /= h.sum() + 1e-9
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    luma.append(g.mean()); sat.append(hsv[..., 1].mean())
    if prev is not None:
        pix.append(np.abs(g - prev).mean()); hd.append(np.abs(h - prevh).sum())
    else:
        pix.append(0); hd.append(0)
    prev, prevh = g, h
pix, hd, luma = np.array(pix), np.array(hd), np.array(luma)
n = len(pix)
loc = np.array([np.median(pix[max(0, i - 6):i + 7]) for i in range(n)])
cut = (hd > 0.55) & (pix > loc * 2.5 + 3)
# fades to/from black count as boundaries too
cuts = [0]
for i in np.where(cut)[0]:
    if i - cuts[-1] >= 6:
        cuts.append(int(i))
cuts.append(n)

# ---- pass 2: per-shot features (optical flow + detail map on 320px frames)
cap = cv2.VideoCapture(src)
def frame_at(idx, w=320):
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, f = cap.read()
    if not ok:
        return None
    return cv2.resize(f, (w, int(round(w * f.shape[0] / f.shape[1]))), interpolation=cv2.INTER_AREA)

shots = []
for sid, (a, b) in enumerate(zip(cuts, cuts[1:])):
    dur = (b - a) / FPS
    rec = dict(id=sid, start=round(a / FPS, 2), end=round(b / FPS, 2), dur=round(dur, 2),
               luma=round(float(luma[a:b].mean()), 1), sat=round(float(np.mean(sat[a:b])), 1))
    if dur >= 0.5:
        m = (a + b) // 2
        f0, f1 = frame_at(m - 1), frame_at(m + 1)
        if f0 is not None and f1 is not None:
            g0, g1 = cv2.cvtColor(f0, cv2.COLOR_BGR2GRAY), cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
            flow = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 15, 3, 5, 1.2, 0) / 2  # px/frame
            mag = np.linalg.norm(flow, axis=2)
            # camera motion = median flow of the border; subject = detail-weighted area
            border = np.concatenate([flow[:12].reshape(-1, 2), flow[-12:].reshape(-1, 2)])
            cam = np.median(border, axis=0)
            lap = np.abs(cv2.Laplacian(cv2.GaussianBlur(g1, (3, 3), 0), cv2.CV_32F))
            lap = cv2.GaussianBlur(lap, (0, 0), 6)
            thr = np.percentile(lap, 90)
            mask = lap > max(thr, lap.mean() * 2.2)
            ys, xs = np.where(mask)
            if len(xs) > 30:
                x0, x1 = np.percentile(xs, [5, 95]); y0, y1 = np.percentile(ys, [5, 95])
                subj_w = (x1 - x0) / g1.shape[1]; subj_h = (y1 - y0) / g1.shape[0]
                cx = float(np.median(xs)) / g1.shape[1]; cy = float(np.median(ys)) / g1.shape[0]
            else:
                subj_w = subj_h = 0; cx = cy = 0.5
            focus = float(lap.max() / (lap.mean() + 1e-6))   # high = sharp subject on soft bg
            rec.update(cam_dx=round(float(cam[0]), 2), cam_dy=round(float(cam[1]), 2),
                       motion=round(float(mag.mean()), 2), subj_w=round(float(subj_w), 2),
                       subj_h=round(float(subj_h), 2), cx=round(cx, 2), cy=round(cy, 2),
                       isolation=round(focus, 1))
            # crude scale class: subject height share of frame
            rec["scale"] = "ECU/CU" if subj_h > 0.62 else ("MS" if subj_h > 0.38 else "WS")
    shots.append(rec)

json.dump(dict(fps=FPS, frames=n, shots=shots), open(out_json, "w"), indent=1)
print(f"{n} frames, {len(shots)} shots, {sum(s['dur'] >= 0.5 for s in shots)} >= 0.5 s")

# ---- contact sheets: one thumb per shot (mid frame), labelled id / time
TW, TH = 240, 100
thumbs = []
for s in shots:
    m = int((s["start"] + s["end"]) / 2 * FPS)
    f = frame_at(m, TW)
    if f is None:
        f = np.zeros((TH, TW, 3), np.uint8)
    f = cv2.resize(f, (TW, TH))
    lab = f"{s['id']} {s['start']:.0f}s {s['dur']:.1f}"
    cv2.rectangle(f, (0, 0), (len(lab) * 9 + 6, 18), (0, 0, 0), -1)
    cv2.putText(f, lab, (3, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
    thumbs.append(f)
COLS, ROWS = 8, 12
for p in range(0, len(thumbs), COLS * ROWS):
    page = thumbs[p:p + COLS * ROWS]
    page += [np.zeros((TH, TW, 3), np.uint8)] * (COLS * ROWS - len(page))
    grid = np.vstack([np.hstack(page[r * COLS:(r + 1) * COLS]) for r in range(ROWS)])
    cv2.imwrite(f"{sheet_prefix}_{p // (COLS * ROWS)}.jpg", grid, [cv2.IMWRITE_JPEG_QUALITY, 85])
