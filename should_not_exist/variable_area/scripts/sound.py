"""VARIABLE AREA sound: the song (1:40.79-2:04.0) played through each shot's silhouette as an equaliser:
horizontal position = frequency (40 Hz-16 kHz, log), silhouette height = gain (-28..+8 dB). Flat horizon at the
start; the city at the end; during the last phrase the song plays unfiltered, printed on the ground."""
import numpy as np, sys
from scipy import signal
import common_va as C; sx = C.sx
x = C.sx.song(C.T0, C.N / sx.FPS); SR = sx.SR
nfft, hop = 4096, 512
f, t, Z = signal.stft(x.T, fs=SR, nperseg=nfft, noverlap=nfft - hop)
fr = np.clip((t * sx.FPS).astype(int), 0, C.N - 1)
xs = np.clip(1919 * np.log(np.maximum(f, 40) / 40) / np.log(16000 / 40), 0, 1919).astype(int)
G = np.zeros((len(f), len(t)))
for j, n in enumerate(fr):
    p = C.profile(n); p = np.convolve(p, np.ones(31) / 31, 'same')
    gdb = -28 + 36 * p[xs]
    if C.shot(n) and C.shot(n)[0] == 435: gdb = np.zeros_like(gdb)   # printed: the song itself
    if n >= 543: gdb = gdb - 40 * min(1, (n - 543) / 14)
    G[:, j] = gdb
G = signal.lfilter([0.15], [1, -0.85], G, axis=1)                    # smooth over time (no zipper)
Zf = Z * (10 ** (G / 20))[None]
_, y = signal.istft(Zf, fs=SR, nperseg=nfft, noverlap=nfft - hop); y = y.T[:len(x)]
sx.write_wav('/home/user/video-editing/should_not_exist/variable_area/build/sound.wav', y)
env = np.abs(y.mean(1)); np.save('/home/user/video-editing/should_not_exist/variable_area/build/env.npy', env.astype(np.float32)); print('ok', len(y) / SR)
