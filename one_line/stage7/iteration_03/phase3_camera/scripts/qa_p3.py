"""QA of the Phase 3 film against Phase 2: spec, black / frozen / duplicated frames, audio, per-frame change and detail,
identical-ness of sequences Phase 3 did not touch."""
import os, json, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P3 = os.path.join(HERE, "renders", "ONE_LINE_P3_CAMERA_1080x1920.mp4")
P2F = os.path.join(os.path.dirname(HERE), "phase2_footage", "frames", "film_p2")
P3F = os.path.join(HERE, "frames", "film_p3")
WAV = "/home/user/superbike_project/one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix.wav"
P2MP4 = os.path.join(os.path.dirname(HERE), "phase2_footage", "renders", "ONE_LINE_P2_FOOTAGE_1080x1920.mp4")
SEQ = [("S1", 0.0, 4.884), ("S2", 4.884, 7.326), ("S3", 7.326, 9.768), ("S4", 9.768, 12.821), ("S5", 12.821, 17.094),
       ("S6", 17.094, 18.926), ("S7", 18.926, 21.978), ("S8", 21.978, 25.0)]
rep = {}
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                                "stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,duration,sample_rate,channels:format=duration,size",
                                "-of", "json", P3], capture_output=True, text=True).stdout)
rep["probe"] = pr
log = subprocess.run(["ffmpeg", "-v", "info", "-i", P3, "-vf", "blackdetect=d=0.03:pix_th=0.05,freezedetect=n=0.001:d=0.5",
                      "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
rep["black"] = [l.strip() for l in log.splitlines() if "black_start" in l]
rep["freeze"] = [l.strip() for l in log.splitlines() if "freeze_" in l]
rep["loudness_summary"] = " ".join(log[log.rfind("Summary:"):].split())


def pcm(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-f", "s16le", "-ac", "2", "-ar", "48000", "-"],
                                        capture_output=True).stdout, np.int16)


a2, a3 = pcm(P2MP4), pcm(P3)
n = min(len(a2), len(a3))
rep["audio_vs_P2"] = {"samples_P2": int(len(a2)), "samples_P3": int(len(a3)),
                      "max_abs_diff": int(np.abs(a2[:n].astype(np.int32) - a3[:n]).max()),
                      "corr": float(np.corrcoef(a2[:n:7].astype(np.float64), a3[:n:7].astype(np.float64))[0, 1])}
rows, prev = [], None
missing = []
for f in range(750):
    p = os.path.join(P3F, f"{f:05d}.png")
    if not os.path.exists(p):
        missing.append(f); continue
    b = cv2.imread(p, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    a = cv2.imread(os.path.join(P2F, f"{f:05d}.png"), cv2.IMREAD_GRAYSCALE).astype(np.float32)
    d = np.abs(a - b)
    hp = lambda x: float((np.abs(x - cv2.GaussianBlur(x, (0, 0), 1.5))).mean())
    dup = float(np.abs(b - prev).mean()) if prev is not None else -1.0
    rows.append((f, float(d.mean()), float((d > 8).mean()), hp(a), hp(b), dup, float(b.mean())))
    prev = b
rep["missing_frames"] = missing
rep["duplicate_consecutive_frames"] = [int(r[0]) for r in rows if 0 <= r[5] < 0.05]
rep["black_frames"] = [int(r[0]) for r in rows if r[6] < 4]
seqrep = {}
for sid, s0, s1 in SEQ:
    r = [x for x in rows if s0 <= x[0] / 30 < s1]
    seqrep[sid] = {"frames": len(r), "mean_abs_change_vs_P2": round(np.mean([x[1] for x in r]), 3),
                   "share_px_changed_gt8": round(np.mean([x[2] for x in r]), 4),
                   "detail_P2": round(np.mean([x[3] for x in r]), 3), "detail_P3": round(np.mean([x[4] for x in r]), 3),
                   "identical_to_P2": sum(1 for x in r if x[1] == 0)}
rep["per_sequence"] = seqrep
json.dump(rep, open(os.path.join(HERE, "qa_p3.json"), "w"), indent=1)
np.savetxt(os.path.join(HERE, "qa_p3_frames.csv"), np.array(rows), delimiter=",",
           header="frame,mean_abs_change_vs_P2,share_changed,detail_P2,detail_P3,diff_to_previous,mean_luma", fmt="%.4f")
print(json.dumps({k: v for k, v in rep.items() if k != "probe"}, indent=1))
for s in pr["streams"]:
    print(s)
print(pr["format"])
