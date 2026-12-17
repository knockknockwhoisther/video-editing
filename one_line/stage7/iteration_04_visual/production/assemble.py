"""Iteration 4 production: assemble the 750-frame master (approved Phase 3 masters + the five approved experiments)
and encode it with the untouched 2C mix.  Nothing existing is overwritten.

Frame sources (all five switches on: S7V="thr=RAMP,cnt=SETTLE,s7sep=PUNCH,s7rel=INK,chase=ARC"):
    0-239     Phase 3 master (no switch reaches t < 8.0)
    240-293   X4 experiment frames (chase=ARC; no other switch acts before 13.9)
    294-414   Phase 3 master
    415-521   X1 experiment frames (thr=RAMP; cnt acts only after 17.40, the others after 19.23)
    522       fresh (its motion-blur samples straddle 17.40, where X1 hands over to X5)
    523-576   X5 experiment frames (cnt=SETTLE; s7sep/s7rel act only from the first cut at 19.231 = f577)
    577-650   fresh (X2 + X3 together)
    651-749   Phase 3 master (S7 pieces have left by about 21.55; checked against fresh renders)
The reuse is verified by re-rendering sample frames with all five switches on (production/verify) and requiring
an exact match.  Output: production/ONE_LINE_IT4_VISUAL_1080x1920.mp4 and a half-size side-by-side vs Phase 3.
"""
import os, sys, subprocess, json, hashlib
import numpy as np, cv2

ST = "/home/user/video-editing/one_line/stage7"
BASE = f"{ST}/iteration_03/phase3_camera/frames/film_p3"
EXP = f"{ST}/iteration_04_visual/experiments/frames"
P = f"{ST}/iteration_04_visual/production"
MIX = f"{ST}/iteration_02c_precision/sound/one_line_2c_mix.wav"
APPROVED = f"{ST}/iteration_03/phase3_camera/renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4"


def src(f):
    if 240 <= f <= 293:
        return f"{EXP}/X4_chase_arc/{f:05d}.png"
    if 415 <= f <= 521:
        return f"{EXP}/X1_throttle_ramp/{f:05d}.png"
    if f == 522 or 577 <= f <= 650:
        return f"{P}/fresh/{f:05d}.png"
    if 523 <= f <= 576:
        return f"{EXP}/X5_counter_settle/{f:05d}.png"
    return f"{BASE}/{f:05d}.png"


def same(a, b):
    x, y = cv2.imread(a), cv2.imread(b)
    return x is not None and y is not None and int(np.abs(x.astype(int) - y.astype(int)).max()) == 0


def main():
    rep = {"verify": {}}
    # 1. reuse checks: fresh all-switch renders must equal the frame the assembly uses
    for f in sorted(int(n[:5]) for n in os.listdir(f"{P}/verify")):
        rep["verify"][f] = {"used": os.path.relpath(src(f), ST), "identical": same(f"{P}/verify/{f:05d}.png", src(f))}
    bad = [f for f, v in rep["verify"].items() if not v["identical"]]
    print("verify:", rep["verify"])
    if bad:
        sys.exit(f"reuse check FAILED for {bad}")
    # 2. assemble (symlinks; nothing copied, nothing overwritten)
    fd = f"{P}/frames"
    os.makedirs(fd, exist_ok=True)
    for f in range(750):
        s = src(f)
        if cv2.imread(s) is None:
            sys.exit(f"missing/unreadable {s}")
        d = f"{fd}/{f:05d}.png"
        if os.path.lexists(d):
            os.remove(d)
        os.symlink(s, d)
    # 3. encode exactly as the Phase 3 master was (render_frames.py encode settings), 2C mix untouched
    out = f"{P}/ONE_LINE_IT4_VISUAL_1080x1920.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", "0", "-i", f"{fd}/%05d.png",
                    "-ss", "0", "-t", "25", "-i", MIX, "-map", "0:v", "-map", "1:a", "-frames:v", "750",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-profile:v", "high",
                    "-r", "30", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out],
                   check=True)
    # 4. side by side vs the approved Phase 3 film (half size each), same audio
    sbs = f"{P}/ONE_LINE_IT4_vs_P3_SIDE_BY_SIDE_1080x960.mp4"
    lab = "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.6:x=12:y=12:text="
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", APPROVED, "-i", out, "-filter_complex",
                    f"[0:v]scale=540:960,{lab}'PHASE 3 (approved)'[a];[1:v]scale=540:960,{lab}'ITERATION 4'[b];[a][b]hstack[v]",
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", sbs], check=True)
    # 5. report
    def md5(p):
        return hashlib.md5(open(p, "rb").read()).hexdigest()
    pr = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=nb_read_frames,codec_name",
                         "-show_entries", "format=duration", "-of", "json", out], capture_output=True, text=True)
    rep.update(output=os.path.relpath(out, ST), output_md5=md5(out), probe=json.loads(pr.stdout),
               protected={"phase3_approved_mp4": md5(APPROVED), "mix_2c_wav": md5(MIX)},
               sources=[["phase3", 0, 239], ["X4", 240, 293], ["phase3", 294, 414], ["X1", 415, 521],
                        ["fresh", 522, 522], ["X5", 523, 576], ["fresh", 577, 650], ["phase3", 651, 749]])
    json.dump(rep, open(f"{P}/production_report.json", "w"), indent=1)
    print(json.dumps({k: rep[k] for k in ("output_md5", "protected")}, indent=1))


if __name__ == "__main__":
    main()
