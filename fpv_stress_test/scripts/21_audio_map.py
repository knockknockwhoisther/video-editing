"""Plot stem envelopes (song / sfx / engine / master) against film time with section markers."""
import soundfile as sf, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import zcore as Z
R = Z.ROOT; fig, ax = plt.subplots(4, 1, figsize=(24, 10), sharex=True)
for a, name in zip(ax, ('song', 'sfx', 'engine', 'mix_master')):
    x, sr = sf.read(f'{R}/build/audio/{name}.wav'); x = x.mean(1) if x.ndim > 1 else x
    hop = sr // 50; e = np.sqrt(np.convolve(x ** 2, np.ones(hop) / hop, 'same'))[::hop]
    a.plot(np.arange(len(e)) / 50, 20 * np.log10(e + 1e-6), lw=0.6); a.set_ylim(-70, 0); a.set_ylabel(name + ' dBFS'); a.grid(alpha=.3)
    for k in range(8): a.axvline(Z.phrase(k), color='r', lw=0.8)
    for s in Z.STABS + Z.COUNTS: a.axvline(s, color='orange', lw=0.5)
ax[-1].set_xticks(np.arange(0, 45, 1)); plt.tight_layout(); plt.savefig(f'{R}/analysis/audio_stem_map.png', dpi=60)
