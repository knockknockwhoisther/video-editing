"""Phase 1: per-shot quality of the current 640x268 source vs the uploaded 1920x804 candidate.
Metrics per shot (5 frames sampled across the used window):
  detail_new   share of the new frame's luma gradient energy that lives ABOVE the old file's Nyquist
               (0 = new file adds nothing over a 3x upscale of the old one; ~0.3+ = real extra detail)
  block_new    8x8 DCT-block edge excess of the new file (1.0 = no blocking; >1.25 visible)
  block_old    same for the old file (its own 8x8 grid)
  sharp_old    Laplacian variance of the old frame (motion blur / softness)
Also writes a crop sheet: old upscaled x3 (bicubic) | new native, same 480x300 region."""
import os, sys, subprocess, json, numpy as np, cv2
OLD = "/home/user/superbike_project/source/footage/superbike_footage_640x268.mp4"
NEW = sys.argv[1]
OFF = 1 / 24                                  # the new file runs one frame later
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = [(43.6, 48.4), (112.0, 116.8), (127.6, 131.2), (244.0, 248.6), (279.2, 281.6), (449.4, 450.0), (488.0, 490.6),
         (617.6, 622.0), (630.0, 636.0), (649.6, 650.6), (664.8, 672.0), (666.0, 674.0), (719.0, 724.4), (753.4, 754.6)]


def grab(p, t, w, h):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", p, "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def blockiness(g):
    g = g.astype(np.float32)
    dx = np.abs(np.diff(g, axis=1)).mean(0)
    dy = np.abs(np.diff(g, axis=0)).mean(1)
    b = lambda d: d[7::8].mean() / (np.delete(d, np.s_[7::8]).mean() + 1e-6)
    return float((b(dx) + b(dy)) / 2)


def detail_above(gn):
    g = gn.astype(np.float32)
    low = cv2.resize(cv2.resize(g, (640, 268), interpolation=cv2.INTER_AREA), (1920, 804), interpolation=cv2.INTER_CUBIC)
    e = lambda x: (np.abs(np.diff(x, axis=1)) ** 2).mean() + (np.abs(np.diff(x, axis=0)) ** 2).mean()
    return float(e(g - low) / (e(g) + 1e-6))


rows, res = [], {}
for a, z in SHOTS:
    ts = np.linspace(a + 0.15, z - 0.15, 5)
    m = {"detail_new": [], "block_new": [], "block_old": [], "sharp_old": [], "sharp_new": []}
    for t in ts:
        o = grab(OLD, t, 640, 268); n = grab(NEW, t + OFF, 1920, 804)
        go, gn = cv2.cvtColor(o, cv2.COLOR_RGB2GRAY), cv2.cvtColor(n, cv2.COLOR_RGB2GRAY)
        m["detail_new"].append(detail_above(gn)); m["block_new"].append(blockiness(gn)); m["block_old"].append(blockiness(go))
        m["sharp_old"].append(float(cv2.Laplacian(go, cv2.CV_32F).var()))
        m["sharp_new"].append(float(cv2.Laplacian(cv2.resize(gn, (640, 268), interpolation=cv2.INTER_AREA), cv2.CV_32F).var()))
    res[f"{a:.1f}-{z:.1f}"] = {k: round(float(np.median(v)), 3) for k, v in m.items()}
    # crop sheet at the middle sample: region around the image's most detailed 480x300 window
    t = ts[2]; o = grab(OLD, t, 640, 268); n = grab(NEW, t + OFF, 1920, 804)
    up = cv2.resize(o, (1920, 804), interpolation=cv2.INTER_CUBIC)
    g = cv2.cvtColor(n, cv2.COLOR_RGB2GRAY).astype(np.float32)
    E = cv2.boxFilter(np.abs(cv2.Laplacian(g, cv2.CV_32F)), -1, (480, 300))
    E[:150, :] = 0; E[-150:, :] = 0; E[:, :240] = 0; E[:, -240:] = 0
    cy, cxx = np.unravel_index(np.argmax(E), E.shape)
    y0, x0 = int(cy - 150), int(cxx - 240)
    A = up[y0:y0 + 300, x0:x0 + 480]; B = n[y0:y0 + 300, x0:x0 + 480]
    row = np.concatenate([A, np.full((300, 8, 3), 255, np.uint8), B], 1)
    lab = np.full((34, row.shape[1], 3), 238, np.uint8)
    cv2.putText(lab, f"SRC {a:.1f}-{z:.1f}s  @{t:.2f}   LEFT: current 640x268 x3 bicubic   RIGHT: upload 1920x804 native",
                (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 1, cv2.LINE_AA)
    rows.append(np.concatenate([lab, row], 0))
    print(a, z, res[f"{a:.1f}-{z:.1f}"], flush=True)
json.dump(res, open(os.path.join(HERE, "quality_metrics.json"), "w"), indent=1)
for i in range(0, len(rows), 7):
    sheet = np.concatenate(rows[i:i + 7], 0)
    cv2.imwrite(os.path.join(HERE, "sheets", f"crops_old_vs_new_{i // 7 + 1}.jpg"), sheet[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90])
