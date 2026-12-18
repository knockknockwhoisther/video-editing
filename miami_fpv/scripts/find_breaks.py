"""Locate kick drop-outs/re-entries: per-beat low-band (40-150 Hz) peak energy."""
import librosa, numpy as np, json
y, sr = librosa.load("source/audio/zindagi_meri_dance_dance.mp3", sr=22050)
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=256)); f = librosa.fft_frequencies(sr=sr, n_fft=2048)
low = S[(f>40)&(f<150)].sum(0); t = librosa.frames_to_time(np.arange(len(low)), sr=sr, hop_length=256)
beats = json.load(open("analysis/song_analysis.json"))["beats"]
vals = []
for b in beats:
    m = (t>=b-0.05)&(t<b+0.12); vals.append(low[m].max() if m.any() else 0)
vals = np.array(vals); ref = np.median(vals); kick = vals > 0.5*ref
prev = True
for b, k in zip(beats, kick):
    if k != prev: print(("KICK IN " if k else "kick out")+f"  {int(b)//60}:{b%60:05.2f}  ({b:.2f}s)")
    prev = k
