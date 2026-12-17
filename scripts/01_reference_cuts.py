"""Frame-accurate cut detection on the reference (50 fps): per-frame luma/colour histogram distance."""
import subprocess, numpy as np, sys, json
src = sys.argv[1]
W, H = 90, 160
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vf", f"scale={W}:{H}", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
n = len(fr)
lum = fr.mean(axis=3)
d = np.abs(np.diff(lum, axis=0)).mean(axis=(1, 2))            # pixel diff
def hist(f):
    h = [np.histogram(f[..., c], 16, (0, 255))[0] for c in range(3)]
    return np.concatenate(h) / f[..., 0].size
hs = np.array([hist(f) for f in fr])
hd = np.abs(np.diff(hs, axis=0)).sum(axis=1)
mean_l = lum.mean(axis=(1, 2)); sat = (fr.max(3) - fr.min(3)).mean(axis=(1, 2))
out = {"n": n, "fps": 50, "pixdiff": d.round(2).tolist(), "histdiff": hd.round(3).tolist(),
       "luma": mean_l.round(1).tolist(), "sat": sat.round(1).tolist()}
json.dump(out, open(sys.argv[2], "w"))
# candidate cuts: local peaks well above neighbourhood
score = d / (np.convolve(d, np.ones(9) / 9, "same") + 2) + hd
cuts = [i + 1 for i in range(1, n - 2) if (d[i] > 14 and score[i] >= score[max(0, i - 2):i + 3].max()) or hd[i] > 0.9]
print(len(cuts), "cuts")
print(" ".join(f"{c/50:.2f}" for c in cuts))
