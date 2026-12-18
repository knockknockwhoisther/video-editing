"""Iteration 5: review material for the premiumness experiments (read-only on all approved masters).

Per experiment (experiments/<name>/):
  <name>_TRIPTYCH_1620x960.mp4         Phase 3 | Iteration 4 approved | experiment, half resolution, labelled, 2C audio
  <name>_EXPERIMENT_1080x1920.mp4       the experiment at full resolution, 2C audio
  <name>_IT4_APPROVED_1080x1920.mp4     the Iteration 4 approved frames for the same window (for A/B toggling)
  <name>_PHASE3_1080x1920.mp4           the Phase 3 approved masters for the same window
  <name>_crops_1to1.jpg                 1:1 pixel crops, Iteration 4 (top) vs experiment (bottom)
  <name>_strip.jpg                      every 3rd frame: Phase 3 / Iteration 4 / experiment rows
Plus experiments/ONE_LINE_IT5_AB_REEL_it4_then_experiment_1080x1920.mp4.
"""
import os, json, subprocess, sys
import numpy as np, cv2

ROOT = "/home/user/video-editing/one_line/stage7"
P3 = f"{ROOT}/iteration_03/phase3_camera/frames/film_p3"
IT4 = f"{ROOT}/iteration_04_visual/production/frames"
MIX = f"{ROOT}/iteration_02c_precision/sound/one_line_2c_mix.wav"
I5 = f"{ROOT}/iteration_05_premium/experiments"
FR = f"{I5}/frames"

EXPS = [  # name, first, last, label, crop frames, crop box (x, y, w, h)
    ("P1_throttle_lit", 415, 525, "P1 THROTTLE: lit stage, key light + cast shadows", [440, 470, 505], (0, 380, 1080, 1100)),
    ("P2_throttle_lit_lineLight", 415, 525, "P2 THROTTLE: P1 + the line lights the world", [440, 470, 505], (0, 380, 1080, 1100)),
    ("P3_s7_prints", 618, 662, "P3 S7: pieces become cut prints (shadow, edge)", [626, 636, 646], (0, 300, 1080, 1200)),
    ("P4_s8_letterpress", 655, 749, "P4 S8: letterpress end card (light, impression)", [680, 715, 745], (160, 700, 900, 760)),
    ("P5_opening_printed", 0, 150, "P5 OPENING: the page is printed (ink impression)", [40, 90, 140], (0, 100, 1080, 1100)),
]
ONLY = sys.argv[1:]


def sh(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def enc(d, a, n, out, t0, crf="17"):
    sh(["ffmpeg", "-y", "-framerate", "30", "-start_number", str(a), "-i", f"{d}/%05d.png",
        "-ss", f"{t0:.4f}", "-t", f"{n / 30:.4f}", "-i", MIX, "-frames:v", str(n),
        "-c:v", "libx264", "-crf", crf, "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-c:a", "aac", "-b:a", "256k", "-shortest", out])


def label(img, txt, col, s=1.0):
    h = int(64 * s)
    cv2.rectangle(img, (0, 0), (img.shape[1], h), (20, 20, 20), -1)
    cv2.putText(img, txt, (int(14 * s), int(44 * s)), cv2.FONT_HERSHEY_SIMPLEX, 1.1 * s, col, max(1, int(2 * s)), cv2.LINE_AA)
    return img


def main():
    rep = json.load(open(f"{I5}/comparison_report.json")) if os.path.exists(f"{I5}/comparison_report.json") else {}
    tmp = f"{I5}/_tmp"
    for name, a, z, lab, crops, box in EXPS:
        if ONLY and name not in ONLY:
            continue
        src = f"{FR}/{name}"
        n = z - a + 1
        if not os.path.isdir(src) or len([f for f in os.listdir(src) if f.endswith(".png")]) < n:
            print("skip (incomplete)", name); continue
        od = f"{I5}/{name}"; os.makedirs(od, exist_ok=True); os.makedirs(tmp, exist_ok=True)
        t0 = a / 30.0
        enc(src, a, n, f"{od}/{name}_EXPERIMENT_1080x1920.mp4", t0)
        enc(IT4, a, n, f"{od}/{name}_IT4_APPROVED_1080x1920.mp4", t0)
        enc(P3, a, n, f"{od}/{name}_PHASE3_1080x1920.mp4", t0)
        d4, d3 = [], []
        for f in range(a, z + 1):
            p, i, e = (cv2.imread(f"{d}/{f:05d}.png") for d in (P3, IT4, src))
            d4.append(float(np.abs(i.astype(np.int16) - e.astype(np.int16)).mean()))
            d3.append(float(np.abs(p.astype(np.int16) - e.astype(np.int16)).mean()))
            sm = [cv2.resize(x, (540, 960), interpolation=cv2.INTER_AREA) for x in (p, i, e)]
            tri = np.hstack([label(sm[0], f"PHASE 3  {f / 30:.2f}s", (230, 230, 230), .5),
                             label(sm[1], "ITERATION 4 (approved)", (120, 200, 255), .5),
                             label(sm[2], name.split("_")[0] + " EXPERIMENT", (90, 220, 90), .5)])
            cv2.imwrite(f"{tmp}/{f:05d}.png", tri, [cv2.IMWRITE_PNG_COMPRESSION, 1])
        enc(tmp, a, n, f"{od}/{name}_TRIPTYCH_1620x960.mp4", t0)
        for q in os.listdir(tmp):
            os.remove(f"{tmp}/{q}")
        x, y, w, h = box
        rows = []
        for f in crops:
            i = cv2.imread(f"{IT4}/{f:05d}.png")[y:y + h, x:x + w]
            e = cv2.imread(f"{src}/{f:05d}.png")[y:y + h, x:x + w]
            rows.append(np.vstack([label(i.copy(), f"IT4 f{f}", (120, 200, 255)), label(e.copy(), f"EXP f{f}", (90, 220, 90))]))
        cv2.imwrite(f"{od}/{name}_crops_1to1.jpg", np.hstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
        fl = list(range(a, z + 1, 3))
        k = 13; blocks = []
        for s in range(0, len(fl), k):
            for d, tag, col in ((P3, "P3", (200, 200, 200)), (IT4, "IT4", (255, 180, 80)), (src, "EXP", (0, 200, 0))):
                row = []
                for f in fl[s:s + k]:
                    t = cv2.resize(cv2.imread(f"{d}/{f:05d}.png"), (135, 240), interpolation=cv2.INTER_AREA)
                    cv2.putText(t, f"{tag} {f / 30:.2f}", (4, 16), 0, 0.42, col, 1)
                    row.append(t)
                while len(row) < k:
                    row.append(np.zeros((240, 135, 3), np.uint8))
                blocks.append(np.hstack(row))
            blocks.append(np.full((8, 135 * k, 3), 40, np.uint8))
        cv2.imwrite(f"{od}/{name}_strip.jpg", np.vstack(blocks), [cv2.IMWRITE_JPEG_QUALITY, 88])
        rep[name] = dict(frames=[a, z], seconds=[round(a / 30, 3), round((z + 1) / 30, 3)],
                         mean_abs_diff_vs_it4=[round(min(d4), 2), round(max(d4), 2)],
                         mean_abs_diff_vs_phase3=[round(min(d3), 2), round(max(d3), 2)])
        print("done", name, rep[name], flush=True)
    if os.path.isdir(tmp) and not os.listdir(tmp):
        os.rmdir(tmp)
    json.dump(rep, open(f"{I5}/comparison_report.json", "w"), indent=1)
    parts = []
    for name, *_ in EXPS:
        od = f"{I5}/{name}"
        if os.path.exists(f"{od}/{name}_EXPERIMENT_1080x1920.mp4"):
            parts += [f"{od}/{name}_IT4_APPROVED_1080x1920.mp4", f"{od}/{name}_EXPERIMENT_1080x1920.mp4"]
    if len(parts) == 2 * len(EXPS):
        lst = f"{I5}/_reel.txt"
        open(lst, "w").writelines(f"file '{p}'\n" for p in parts)
        sh(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-preset", "slow",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart",
            f"{I5}/ONE_LINE_IT5_AB_REEL_it4_then_experiment_1080x1920.mp4"])
        os.remove(lst)


if __name__ == "__main__":
    main()
