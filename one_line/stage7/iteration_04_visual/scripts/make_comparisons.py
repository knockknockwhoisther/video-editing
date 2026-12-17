"""Iteration 4 — build the review material for the five visual experiments (read-only on the approved masters).

For each experiment window:
  experiments/<name>/<name>_EXPERIMENT_1080x1920.mp4      the experiment at full resolution, with the 2C mix for that window
  experiments/<name>/<name>_BASELINE_1080x1920.mp4        the approved Phase 3 masters for the same window (A/B toggling)
  experiments/<name>/<name>_SIDE_BY_SIDE_2160x1920.mp4    baseline | experiment, full resolution, labelled
  experiments/<name>/<name>_crops.jpg                     1:1 pixel crops (baseline above, experiment below) of key frames
  experiments/<name>/<name>_strip.jpg                     every 3rd frame, baseline row vs experiment row
Plus experiments/ONE_LINE_IT4_EXPERIMENTS_AB_REEL_1080x1920.mp4: for each experiment, baseline then experiment.
Run:  python3 make_comparisons.py
"""
import os, json, subprocess
import numpy as np, cv2

ROOT = "/home/user/video-editing/one_line/stage7"
BASE = f"{ROOT}/iteration_03/phase3_camera/frames/film_p3"
MIX = f"{ROOT}/iteration_02c_precision/sound/one_line_2c_mix.wav"
IT4 = f"{ROOT}/iteration_04_visual"
FR = f"{IT4}/experiments/frames"

EXPS = [  # name, S7V, first, last, label, crop frames, crop box (x, y, w, h) at 1080x1920
    ("X1_throttle_ramp", "thr=RAMP", 415, 525, "X1 THROTTLE: whip / stillness at the O / push", [450, 480, 500], (0, 300, 1080, 1100)),
    ("X5_counter_settle", "cnt=SETTLE", 518, 580, "X5 COUNTER: arrive, then hold still", [528, 545, 570], (100, 200, 880, 1200)),
    ("X2_s7_punch", "s7sep=PUNCH", 565, 600, "X2 S6>S7: a hard punch-in on the first cut", [575, 577, 583], (240, 300, 840, 1000)),
    ("X3_s7_ink_release", "s7rel=INK", 584, 650, "X3 S7 RELEASE: charge lost into ink, not grey", [600, 615, 625], (0, 400, 1080, 1000)),
    ("X4_chase_arc", "chase=ARC", 240, 293, "X4 CHASE: off-axis approach to SPEED / FIG.10", [255, 267, 280], (0, 0, 1080, 1300)),
]


def sh(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def enc(pattern_dir, a, n, out, audio_t0=None, vf=None, fps=30):
    cmd = ["ffmpeg", "-y", "-framerate", str(fps), "-start_number", str(a), "-i", f"{pattern_dir}/%05d.png"]
    if audio_t0 is not None:
        cmd += ["-ss", f"{audio_t0:.4f}", "-t", f"{n / fps:.4f}", "-i", MIX]
    cmd += ["-frames:v", str(n)]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-c:v", "libx264", "-crf", "17", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    if audio_t0 is not None:
        cmd += ["-c:a", "aac", "-b:a", "256k", "-shortest"]
    sh(cmd + [out])


def label(img, txt, col):
    cv2.rectangle(img, (0, 0), (img.shape[1], 64), (20, 20, 20), -1)
    cv2.putText(img, txt, (20, 44), cv2.FONT_HERSHEY_SIMPLEX, 1.2, col, 2, cv2.LINE_AA)
    return img


def main():
    report = {}
    tmp = f"{IT4}/experiments/_sbs_tmp"
    for name, v, a, z, lab, crops, box in EXPS:
        src = f"{FR}/{name}"
        if not os.path.isdir(src) or len(os.listdir(src)) < z - a + 1:
            print("skip (incomplete)", name); continue
        od = f"{IT4}/experiments/{name}"
        os.makedirs(od, exist_ok=True)
        n = z - a + 1
        t0 = a / 30.0
        enc(src, a, n, f"{od}/{name}_EXPERIMENT_1080x1920.mp4", t0)
        enc(BASE, a, n, f"{od}/{name}_BASELINE_1080x1920.mp4", t0)
        # side by side, full resolution, labelled
        os.makedirs(tmp, exist_ok=True)
        diffs = []
        for f in range(a, z + 1):
            b = cv2.imread(f"{BASE}/{f:05d}.png"); e = cv2.imread(f"{src}/{f:05d}.png")
            diffs.append(float(np.abs(b.astype(np.int16) - e.astype(np.int16)).mean()))
            sbs = np.hstack([label(b.copy(), f"BASELINE (Phase 3)  f{f}  {f / 30:.2f}s", (230, 230, 230)),
                             label(e.copy(), f"{lab}  f{f}", (90, 220, 90))])
            cv2.imwrite(f"{tmp}/{f:05d}.png", sbs, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        enc(tmp, a, n, f"{od}/{name}_SIDE_BY_SIDE_2160x1920.mp4", t0)
        for p in os.listdir(tmp):
            os.remove(f"{tmp}/{p}")
        # 1:1 crops
        x, y, w, h = box
        rows = []
        for f in crops:
            b = cv2.imread(f"{BASE}/{f:05d}.png")[y:y + h, x:x + w]
            e = cv2.imread(f"{src}/{f:05d}.png")[y:y + h, x:x + w]
            rows.append(np.vstack([label(b.copy(), f"BASE f{f}", (230, 230, 230)), label(e.copy(), f"EXP f{f}", (90, 220, 90))]))
        cv2.imwrite(f"{od}/{name}_crops_1to1.jpg", np.hstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
        # strip
        fl = list(range(a, z + 1, 3))
        tb = [cv2.resize(cv2.imread(f"{BASE}/{f:05d}.png"), (135, 240)) for f in fl]
        te = [cv2.resize(cv2.imread(f"{src}/{f:05d}.png"), (135, 240)) for f in fl]
        k = 13
        blocks = []
        for i in range(0, len(fl), k):
            rb = tb[i:i + k]; re_ = te[i:i + k]
            while len(rb) < k:
                rb.append(np.zeros_like(tb[0])); re_.append(np.zeros_like(tb[0]))
            for j, f in enumerate(fl[i:i + k]):
                cv2.putText(rb[j], f"{f / 30:.2f}", (4, 16), 0, 0.45, (0, 0, 255), 1)
                cv2.putText(re_[j], "EXP", (4, 16), 0, 0.45, (0, 200, 0), 1)
            blocks += [np.hstack(rb), np.hstack(re_), np.full((8, 135 * k, 3), 40, np.uint8)]
        cv2.imwrite(f"{od}/{name}_strip.jpg", np.vstack(blocks), [cv2.IMWRITE_JPEG_QUALITY, 88])
        report[name] = dict(s7v=v, frames=[a, z], seconds=[round(a / 30, 3), round((z + 1) / 30, 3)],
                            mean_abs_diff_vs_baseline=[round(min(diffs), 2), round(max(diffs), 2)])
        print("done", name, report[name])
    os.rmdir(tmp) if os.path.isdir(tmp) and not os.listdir(tmp) else None
    # A/B reel: per experiment, baseline then experiment (each with its own audio), 0.5 s slate between
    parts = []
    for name, *_ in EXPS:
        od = f"{IT4}/experiments/{name}"
        if os.path.exists(f"{od}/{name}_EXPERIMENT_1080x1920.mp4"):
            parts += [f"{od}/{name}_BASELINE_1080x1920.mp4", f"{od}/{name}_EXPERIMENT_1080x1920.mp4"]
    if parts:
        lst = f"{IT4}/experiments/_reel.txt"
        with open(lst, "w") as fh:
            fh.writelines(f"file '{p}'\n" for p in parts)
        sh(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
            f"{IT4}/experiments/ONE_LINE_IT4_EXPERIMENTS_AB_REEL_baseline_then_experiment_1080x1920.mp4"])
        os.remove(lst)
    json.dump(report, open(f"{IT4}/experiments/comparison_report.json", "w"), indent=1)


if __name__ == "__main__":
    main()
