"""Music structure: tempo, beat grid, per-bar energy in bands, novelty (section changes)."""
import sys, json, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__file__))
import _beatlib as B
src = sys.argv[1]
y = B.load_audio(src); SR = B.SR
env, fr = B.onset_env(y)
beats, bpm = B.track_beats(env, fr)
# band energies via STFT
hop, n = 512, 2048
frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * np.hanning(n)
S = np.abs(np.fft.rfft(frames, axis=1)) ** 2
f = np.fft.rfftfreq(n, 1 / SR)
band = lambda lo, hi: S[:, (f >= lo) & (f < hi)].sum(1)
low, mid, high = band(30, 150), band(300, 3000), band(5000, 11000)
t = np.arange(len(S)) * hop / SR
# bars of 4 beats
rows = []
for i in range(0, len(beats) - 4, 4):
    a, b = beats[i], beats[i + 4]
    m = (t >= a) & (t < b)
    e = (env[:len(t)][m]).mean()
    rows.append(dict(bar=i // 4, t=round(float(a), 2), low=float(low[m].mean()), mid=float(mid[m].mean()),
                     high=float(high[m].mean()), onset=float(e)))
for k in ["low", "mid", "high", "onset"]:
    mx = max(r[k] for r in rows)
    for r in rows: r[k] = round(r[k] / mx, 2)
# novelty: change in band profile between consecutive 2-bar blocks
vec = np.array([[r["low"], r["mid"], r["high"], r["onset"]] for r in rows])
nov = np.r_[0, np.abs(np.diff(vec, axis=0)).sum(1)]
for r, nv in zip(rows, nov): r["novelty"] = round(float(nv), 2)
json.dump(dict(bpm=bpm, beats=beats.round(3).tolist(), bars=rows), open(sys.argv[2], "w"), indent=0)
print(f"tempo {bpm:.1f} bpm, {len(beats)} beats, beat = {60/bpm:.3f}s, bar = {240/bpm:.2f}s")
print(" bar     t   low  mid high onset  nov")
for r in rows:
    bar = "#" * int(r["low"] * 10)
    print(f"{r['bar']:4d} {r['t']:6.1f}  {r['low']:.2f} {r['mid']:.2f} {r['high']:.2f}  {r['onset']:.2f}  {r['novelty']:.2f} {bar}")
