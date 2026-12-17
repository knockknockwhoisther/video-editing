"""2C reference cut over the same three windows (read-only on the 2C mix), and one back-to-back review reel:
2C reference, then A, B, C (each 12.0 s, separated by 1 s black cards). In the review reel ONLY, each item is
gain-matched to -23 LUFS integrated (a plain gain, no limiting) so that loudness does not decide the comparison."""
import sys, subprocess, json
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from proof_lib import *
sr, x = wavfile.read(ROOT + "one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix.wav")
x = (x.astype(np.float32) / 32768.0)
ref = proof_audio(x)
out = P4 + "comparison/"
write(out + "ONE_LINE_P4_2C_REFERENCE_PROOFCUT_f32.wav", ref)        # the 2C mastered mix, excerpted (no new processing)
proof_video(out + "ONE_LINE_P4_2C_REFERENCE_PROOFCUT_f32.wav", out + "ONE_LINE_P4_2C_REFERENCE_PROOFCUT_1080x1920.mp4", "2C (current)")
import pyloudnorm as pyln
LU = {}
for tag, wavp in [("2C", out + "ONE_LINE_P4_2C_REFERENCE_PROOFCUT_f32.wav")] + [(d, P4 + f"direction_{d}/ONE_LINE_P4_DIRECTION_{d}_PROOF_POSTMASTER_f32.wav") for d in "ABC"]:
    _, w = wavfile.read(wavp); LU[tag] = pyln.Meter(SR).integrated_loudness(w.astype(np.float64))
GAIN = {k: -23.0 - v for k, v in LU.items()}
items = [("2C REFERENCE  (current mix)", out + "ONE_LINE_P4_2C_REFERENCE_PROOFCUT_1080x1920.mp4")] + \
        [(f"DIRECTION {d}", P4 + f"direction_{d}/ONE_LINE_P4_DIRECTION_{d}_PROOF_1080x1920.mp4") for d in "ABC"]
tags = ["2C", "A", "B", "C"]
font = FONT.replace(":", "\\:")
inputs, fc, n = [], "", 0
for k, (lab, f) in enumerate(items):
    inputs += ["-i", f]
    fc += (f"color=c=black:s=1080x1920:r=30:d=1.0,drawtext=fontfile='{font}':text='{lab}':fontcolor=0xd0d0d0:fontsize=40:x=(w-text_w)/2:y=(h-text_h)/2,format=yuv420p[c{k}];"
           f"anullsrc=r=48000:cl=stereo,atrim=0:1.0[s{k}];[{k}:v]format=yuv420p,setsar=1[v{k}];[{k}:a]aresample=48000,volume={GAIN[tags[k]]:.2f}dB[a{k}];")
fc += "".join(f"[c{k}][s{k}][v{k}][a{k}]" for k in range(len(items))) + f"concat=n={2*len(items)}:v=1:a=1[v][a]"
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20",
                "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
                out + "ONE_LINE_P4_REVIEW_2C_A_B_C_back_to_back_LOUDNESS_MATCHED_-23LUFS_1080x1920.mp4"], check=True)
json.dump(dict(reference_2c=measure(ref), review_reel_gain_db={k: round(v, 2) for k, v in GAIN.items()}, integrated_lufs={k: round(v, 2) for k, v in LU.items()}, note="2C reference = the existing mastered 2C mix cut to the same three windows; the A/B/C proofs are post-master at their natural levels (no loudness matching)"),
          open(out + "reference_2c_measure.json", "w"), indent=1)
print(measure(ref))
