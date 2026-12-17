"""Diagnostic figure for a proof WAV: log spectrogram, 50 ms level, section boundaries, and a click detector
(isolated sample-to-sample jumps far above the local signal slope)."""
import sys, json, numpy as np
from scipy.io import wavfile
import librosa, librosa.display as ld
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
p, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
sr, x = wavfile.read(p); m = x.mean(1)
S = librosa.amplitude_to_db(np.abs(librosa.stft(m, n_fft=2048, hop_length=256)), ref=np.max)
fig, ax = plt.subplots(2, 1, figsize=(16, 7), sharex=True, gridspec_kw=dict(height_ratios=[3, 1]))
ld.specshow(S, sr=sr, hop_length=256, x_axis="time", y_axis="log", ax=ax[0], cmap="magma", vmin=-85); ax[0].set_title(title)
e = [20 * np.log10(np.sqrt((m[i:i + 2400] ** 2).mean()) + 1e-9) for i in range(0, len(m) - 2400, 1200)]
ax[1].plot(np.arange(len(e)) * 0.025, e, color="#141414", lw=0.8); ax[1].set_ylim(-70, 0); ax[1].set_ylabel("50 ms rms dBFS")
marks = [(0, "3.40"), (1.48, "DROP"), (2.0, "FOLD"), (3.07, "WALL"), (4.0, "slug"), (4.4, "12.00"), (4.7, "TR0"), (5.6, "CATCH"), (6.35, "THROTTLE"), (6.8, "slug"), (7.2, "19.10"),
         (7.331, "cut1"), (8.704, "SPINE"), (10.078, "LOCK"), (11.13, "slate")]
for a in ax:
    for t, n in marks: a.axvline(t, color="#2a7", lw=0.6, ls="--")
for t, n in marks: ax[1].text(t + 0.02, -66, n, fontsize=7)
d = np.abs(np.diff(m)); loc = np.convolve(d, np.ones(97) / 97, "same")
clk = np.where((d > 0.05) & (d > 25 * loc))[0]
ax[1].plot(clk / sr, np.full(len(clk), -5), "rv", ms=4)
plt.tight_layout(); plt.savefig(out, dpi=80)
print(json.dumps(dict(clicks=len(clk), click_times=[round(c / sr, 3) for c in clk[:20]])))
