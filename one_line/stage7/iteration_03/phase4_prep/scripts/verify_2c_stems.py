"""Verify the exported stems against the original 2C mix (read-only on the original)."""
import os, sys, json, subprocess, numpy as np
from scipy.io import wavfile
sys.path.insert(0, "/home/user/superbike_project/scripts"); sys.path.insert(0, "/home/user/superbike_project/concepts/_lib")
from sb import audio as A
import cx
D = sys.argv[1]; ORIG = "/home/user/superbike_project/one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix.wav"
rd = lambda p: wavfile.read(p)[1]
orig = rd(ORIG).astype(np.int32); regen = rd(os.path.join(D, "_regenerated_2c_mix_check.wav")).astype(np.int32)
S = {n: rd(os.path.join(D, n)).astype(np.float32) for n in sorted(os.listdir(D)) if n.startswith("ONE_LINE_2C_STEM")}
r = {}
r["regenerated_vs_original_identical_samples"] = bool(np.array_equal(orig, regen)); r["regenerated_vs_original_max_lsb"] = int(np.abs(orig - regen).max())
tot = sum(S.values()); ref = orig / 32767.0
k = int(0.01 * A.SR)
# rebuild through the mix's own master chain: look-ahead limiter, (fade already in stems), true-peak limiter, 16-bit
x = A.limiter(tot.copy()); x = cx.tp_limit(x); q = (np.clip(x, -1, 1) * 32767).astype(np.int32)
r["stems_through_master_chain_vs_original_max_lsb"] = int(np.abs(q - orig).max())
r["stems_through_master_chain_vs_original_max_lsb_excl_last_10ms"] = int(np.abs(q - orig)[:-k].max())
r["stems_through_master_chain_identical_samples_share"] = round(float((q == orig).all(1).mean()), 6)
e = tot - ref
r["raw_sum_vs_mix_residual_db"] = round(float(10 * np.log10((e ** 2).mean() / (ref ** 2).mean())), 1)
r["raw_sum_peak_dbfs"] = round(float(20 * np.log10(np.abs(tot).max())), 2)
gr = 20 * np.log10(np.maximum(np.abs(ref).max(1), 1e-9) / np.maximum(np.abs(tot).max(1), 1e-9))
r["limiter_active_share_of_time_gt_0p5dB"] = round(float((gr < -0.5).mean()), 4)
def lufs(y, name):
    p = f"/tmp/claude-0/s/636408174167/scratchpad/_{name}.wav"; wavfile.write(p, A.SR, y.astype(np.float32))
    o = subprocess.run(["ffmpeg", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = o[o.rfind("Summary:"):].split()
    os.remove(p)
    return dict(integrated_lufs=float(s[s.index("I:") + 1]), true_peak_dbtp=float(s[s.index("Peak:") + 1]))
SR = A.SR
for n, y in S.items():
    nz = np.nonzero(np.abs(y).max(1) > 1e-6)[0]
    r[n] = dict(**lufs(y, n[:-4]), sample_peak_dbfs=round(float(20 * np.log10(np.abs(y).max())), 2),
                active_from_s=round(nz[0] / SR, 3) if len(nz) else None, active_to_s=round(nz[-1] / SR, 3) if len(nz) else None)
json.dump(r, open(os.path.join(D, "stem_verification.json"), "w"), indent=1); print(json.dumps(r, indent=1))
