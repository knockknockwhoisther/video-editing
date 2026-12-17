"""QA of the Phase 2 film against 2C: spec, black/frozen frames, audio, and per-frame change + detail (from PNG frames)."""
import os, json, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
P2 = os.path.join(HERE, "renders", "ONE_LINE_P2_FOOTAGE_1080x1920.mp4")
C2F = "/home/user/superbike_project/one_line/stage7/iteration_02c_precision/frames/film2c_full"
P2F = os.path.join(HERE, "frames", "film_p2")
SEQ = [("S1", 0.0, 4.884), ("S2", 4.884, 7.326), ("S3", 7.326, 9.768), ("S4", 9.768, 12.821), ("S5", 12.821, 17.094),
       ("S6", 17.094, 18.926), ("S7", 18.926, 21.978), ("S8", 21.978, 25.0)]
rep = {}
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                                "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,duration,sample_rate,channels:format=duration,size",
                                "-of", "json", P2], capture_output=True, text=True).stdout)
rep["probe"] = pr
log = subprocess.run(["ffmpeg", "-v", "info", "-i", P2, "-vf", "blackdetect=d=0.03:pix_th=0.05,freezedetect=n=0.001:d=0.5",
                      "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
rep["black"] = [l.strip() for l in log.splitlines() if "black_start" in l]
rep["freeze"] = [l.strip() for l in log.splitlines() if "freeze_" in l]
tail = log[log.rfind("Summary:"):]
rep["loudness_summary"] = " ".join(tail.split())
# per frame: change vs 2C, and fine detail (high-pass energy) in both
rows = []
for f in range(750):
    a = cv2.imread(os.path.join(C2F, f"{f:05d}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    b = cv2.imread(os.path.join(P2F, f"{f:05d}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    d = np.abs(a - b)
    hp = lambda x: float((np.abs(x - cv2.GaussianBlur(x, (0, 0), 1.5))).mean())
    rows.append((f, float(d.mean()), float((d > 8).mean()), hp(a), hp(b)))
seqrep = {}
for sid, s0, s1 in SEQ:
    r = [x for x in rows if s0 <= x[0] / 30 < s1]
    seqrep[sid] = {"frames": len(r), "mean_abs_change": round(np.mean([x[1] for x in r]), 3),
                   "share_px_changed_gt8": round(np.mean([x[2] for x in r]), 4),
                   "detail_2C": round(np.mean([x[3] for x in r]), 3), "detail_P2": round(np.mean([x[4] for x in r]), 3),
                   "identical_frames": sum(1 for x in r if x[1] == 0)}
rep["per_sequence"] = seqrep
json.dump(rep, open(os.path.join(HERE, "qa_p2.json"), "w"), indent=1)
np.savetxt(os.path.join(HERE, "qa_p2_frames.csv"), np.array(rows), delimiter=",", header="frame,mean_abs_change,share_changed,detail_2C,detail_P2", fmt="%.4f")
print(json.dumps({k: v for k, v in rep.items() if k != "probe"}, indent=1))
for s in pr["streams"]:
    print(s)
print(pr["format"])
