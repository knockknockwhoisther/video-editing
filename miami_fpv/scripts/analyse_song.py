"""Song analysis: tempo, beat grid, 5 s RMS energy map, onset strength map, energy plot."""
import librosa, numpy as np, json, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
src = "source/audio/zindagi_meri_dance_dance.mp3"
y, sr = librosa.load(src, sr=22050, mono=True)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
bt = librosa.frames_to_time(beats, sr=sr)
rms = librosa.feature.rms(y=y)[0]; t = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
onset = librosa.onset.onset_strength(y=y, sr=sr)
win = 5.0; rows = []
for s in np.arange(0, t[-1], win):
    m = (t >= s) & (t < s + win)
    rows.append((round(float(s),1), round(float(20*np.log10(rms[m].mean()+1e-9)),1), round(float(onset[m[:len(onset)]].mean()),2)))
json.dump({"tempo": float(np.atleast_1d(tempo)[0]), "beats": [round(float(b),3) for b in bt], "energy_5s": rows},
          open("analysis/song_analysis.json","w"), indent=1)
print("tempo", np.atleast_1d(tempo)[0], "beats", len(bt), "first beats", bt[:8].round(2))
print("median beat interval", np.median(np.diff(bt)).round(3))
for r in rows: print(f"{int(r[0])//60}:{int(r[0])%60:02d}  {r[1]:6.1f} dB  onset {r[2]:.2f}  " + "#"*int(max(0,(r[1]+30))*1.5))
fig, ax = plt.subplots(figsize=(16,3)); ax.plot(t, 20*np.log10(rms+1e-9), lw=.4)
ax.set_xticks(np.arange(0, t[-1], 15)); ax.set_xticklabels([f"{int(x)//60}:{int(x)%60:02d}" for x in np.arange(0,t[-1],15)], fontsize=7)
ax.set_ylim(-45,0); ax.grid(alpha=.3); ax.set_title("Zindagi Meri Dance Dance — RMS dB"); fig.tight_layout(); fig.savefig("analysis/song_energy.png", dpi=110)
