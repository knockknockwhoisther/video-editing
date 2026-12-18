"""Per-film-frame music features for the song section 90.58 s -> 148.0 s: bass and vocal envelopes (0..1) and kick
frames. Film frame n <-> song time 90.58 + n/23.976."""
import numpy as np, librosa, json
from scipy.signal import find_peaks
S0 = 90.58; DUR = 57.6; FPS = 24000 / 1001
y, sr = librosa.load('/home/user/video-editing/fpv_stress_test/build/audio/song_full_48k.wav', sr=22050, offset=S0, duration=DUR)
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=256)); f = librosa.fft_frequencies(sr=sr, n_fft=2048); t = librosa.times_like(S[0], sr=sr, hop_length=256)
H, P = librosa.decompose.hpss(S)
bass = S[(f > 30) & (f < 130)].mean(0); voc = H[(f > 300) & (f < 3400)].mean(0)
lo = S[(f > 30) & (f < 120)].sum(0); d = np.maximum(0, np.diff(lo, prepend=lo[0])); pk, _ = find_peaks(d, height=np.percentile(d, 93), distance=int(0.4 * sr / 256))
nf = int(DUR * FPS); ft = np.arange(nf) / FPS
def env(x): x = np.interp(ft, t, x); x = np.convolve(x, np.ones(3) / 3, 'same'); return (x / np.percentile(x, 98)).clip(0, 1.2)
kicks = sorted(set(int(round(t[p] * FPS)) for p in pk))
json.dump(dict(bass=env(bass).tolist(), voc=env(voc).tolist(), kicks=kicks), open('/home/user/video-editing/now/analysis/music.json', 'w'))
print(len(kicks), kicks[:40])
