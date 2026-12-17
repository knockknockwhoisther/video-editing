"""Section contact sheets + motion/tone metrics of the approved Phase 3 film, read from its PNG masters
(frames/film_p3, identical to the baseline encode's source). Read-only."""
import os, json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F = "/home/user/video-editing/one_line/stage7/iteration_03/phase3_camera/frames/film_p3/"
OUT = "/home/user/video-editing/one_line/stage7/iteration_04_visual/audit/"
FONT = ImageFont.truetype("/home/user/video-editing/graphics/fonts/IBMPlexMono-Medium.ttf", 14)
SEC = [("01_opening_drop", 0, 4.884), ("02_fold", 4.884, 7.30), ("03_chase_portal", 7.30, 9.768), ("04_corridor", 9.768, 12.30),
       ("05_time_relief", 12.30, 13.95), ("06_throttle", 13.95, 17.40), ("07_counter", 17.40, 19.23), ("08_s7_cut", 19.23, 21.978), ("09_s8_lock", 21.978, 25.0)]
def load(i, w=1080):
    im = cv2.imread(F + f"{i:05d}.png")[:, :, ::-1]
    return im if w == 1080 else cv2.resize(im, (w, int(w * 16 / 9)), interpolation=cv2.INTER_AREA)
# metrics
small = [cv2.cvtColor(load(i, 180), cv2.COLOR_RGB2GRAY) for i in range(750)]
met = []
for i in range(750):
    im = load(i, 270); g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)
    red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 80)
    flow = np.zeros(1)
    if i:
        fl = cv2.calcOpticalFlowFarneback(small[i - 1], small[i], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.linalg.norm(fl, axis=2); flow = mag
    ed = cv2.Canny((g * 255).astype(np.uint8), 60, 160).mean() / 255
    met.append(dict(f=i, t=round(i / 30, 3), luma=round(float(g.mean()), 3), luma_sd=round(float(g.std()), 3),
                    red_pct=round(float(red.mean() * 100), 2), edge=round(float(ed), 4),
                    flow_mean=round(float(flow.mean()) * 6, 2), flow_p95=round(float(np.percentile(flow, 95)) * 6, 2),
                    flow_sd=round(float(flow.std()) * 6, 2)))   # px per frame at 1080 width
json.dump(met, open(OUT + "film_metrics.json", "w"))
# per-section summary
summ = []
for n, a, b in SEC:
    m = [x for x in met if a <= x["t"] < b]
    k = lambda key: round(float(np.mean([x[key] for x in m])), 3)
    summ.append(dict(section=n, frames=len(m), luma=k("luma"), contrast=k("luma_sd"), red_pct=k("red_pct"), edge=k("edge"),
                     flow_mean=k("flow_mean"), flow_p95=k("flow_p95"), flow_sd_over_mean=round(float(np.std([x["flow_mean"] for x in m]) / (np.mean([x["flow_mean"] for x in m]) + 1e-6)), 2)))
json.dump(summ, open(OUT + "section_metrics.json", "w"), indent=1)
for s in summ: print(s)
# contact sheets: every 3rd frame, 8 columns, 200x356 tiles
for n, a, b in SEC:
    fr = list(range(int(round(a * 30)), int(round(b * 30)), 3))
    cols = 10; W, H = 180, 320; rows = (len(fr) + cols - 1) // cols
    sh = Image.new("RGB", (cols * (W + 4) + 4, rows * (H + 22) + 4), (30, 30, 30)); d = ImageDraw.Draw(sh)
    for k, i in enumerate(fr):
        x = 4 + (k % cols) * (W + 4); y = 4 + (k // cols) * (H + 22)
        sh.paste(Image.fromarray(load(i, W)), (x, y + 18)); d.text((x + 2, y + 2), f"{i} {i/30:.2f}", fill=(230, 230, 230), font=FONT)
    sh.save(OUT + f"sheet_{n}.jpg", quality=86)
