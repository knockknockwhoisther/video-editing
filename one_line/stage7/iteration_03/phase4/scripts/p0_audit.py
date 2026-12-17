"""Phase 4 / Phase 0 audit: objective analysis of the 2C mix, its four stems, the song and the footage audio.
Read-only on all inputs.  Writes audit/p0_audit.json and audit/*.png."""
import json, os, subprocess, numpy as np, librosa, pyloudnorm as pyln
from scipy.io import wavfile
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = "/home/user/video-editing/"
MIX = R + "one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix.wav"
ST = R + "one_line/stage7/iteration_03/phase4_prep/stems_2c/"
SONG = R + "source/audio/gangsta_gangsta.mp3"; FOOT = R + "source/footage/superbike_footage_640x268.mp4"
EV = json.load(open(R + "one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix_events.json"))
SR = 48000
SEC = [("Opening + DROP", 0, 4.884), ("THE FOLD", 4.884, 7.30), ("Chase + PORTAL", 7.30, 9.768), ("Corridor", 9.768, 12.30),
       ("TIME RELIEF + whip", 12.30, 13.95), ("THROTTLE", 13.95, 17.40), ("Counter + transition", 17.40, 19.23),
       ("S7 THE CUT", 19.23, 21.978), ("S8 LOCK + slate", 21.978, 25.0)]
def rd(p):
    sr, x = wavfile.read(p); x = x.astype(np.float32)
    if x.dtype != np.float32 or np.abs(x).max() > 2: pass
    if np.issubdtype(wavfile.read(p)[1].dtype, np.integer): x = x / 32768.0
    return x
def dec(p, t0=None, dur=None, sr=SR):
    a = ["ffmpeg", "-v", "error"] + (["-ss", str(t0)] if t0 is not None else []) + (["-t", str(dur)] if dur else []) + ["-i", p, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).reshape(-1, 2)
mix = rd(MIX)
stems = {n: rd(ST + f) for n, f in (("music", "ONE_LINE_2C_STEM_1_MUSIC.wav"), ("fx", "ONE_LINE_2C_STEM_2_FX.wav"), ("engine", "ONE_LINE_2C_STEM_3_ENGINE.wav"), ("room", "ONE_LINE_2C_STEM_4_ROOMTONE.wav"))}
meter = pyln.Meter(SR, block_size=0.4)
db = lambda x: float(20 * np.log10(max(x, 1e-9)))
rep = {"sections": []}
for name, a, b in SEC:
    i0, i1 = int(a * SR), int(b * SR); seg = mix[i0:i1]
    d = dict(section=name, t0=a, t1=b, mix_rms_dbfs=round(db(np.sqrt((seg ** 2).mean())), 1), mix_peak_dbfs=round(db(np.abs(seg).max()), 1))
    d["crest_db"] = round(d["mix_peak_dbfs"] - d["mix_rms_dbfs"], 1)
    tot = sum(float((stems[k][i0:i1] ** 2).sum()) for k in stems) + 1e-12
    d["energy_share"] = {k: round(float((stems[k][i0:i1] ** 2).sum()) / tot, 3) for k in stems}
    d["designed_events"] = sum(1 for t, _ in EV if a <= t < b); d["events_per_s"] = round(d["designed_events"] / (b - a), 1)
    S = np.abs(librosa.stft(seg.mean(1), n_fft=4096, hop_length=1024)); f = librosa.fft_frequencies(sr=SR, n_fft=4096)
    d["spectral_centroid_hz"] = int((S * f[:, None]).sum() / S.sum())
    e = (S ** 2).sum(1); d["band_share"] = {"sub<60": round(float(e[f < 60].sum() / e.sum()), 3), "60-250": round(float(e[(f >= 60) & (f < 250)].sum() / e.sum()), 3),
          "250-2k": round(float(e[(f >= 250) & (f < 2000)].sum() / e.sum()), 3), "2k-8k": round(float(e[(f >= 2000) & (f < 8000)].sum() / e.sum()), 3), ">8k": round(float(e[f >= 8000].sum() / e.sum()), 3)}
    rep["sections"].append(d)
# short-term loudness curve (3 s window) and momentary (0.4 s): dynamic arc
def curve(x, w):
    hop = int(0.1 * SR); n = int(w * SR); out = []
    for i in range(0, len(x) - n, hop):
        try: out.append(meter.integrated_loudness(x[i:i + n]) if w >= 0.4 else 0)
        except Exception: out.append(-70)
    return np.array(out)
m400 = []; hop = int(0.1 * SR)
for i in range(0, len(mix) - int(0.4 * SR), hop):
    seg = mix[i:i + int(0.4 * SR)]; k = librosa.A_weighting if False else None
    m400.append(db(np.sqrt((seg ** 2).mean())))
m400 = np.array(m400)
rep["rms400_range_db"] = dict(p10=round(float(np.percentile(m400[m400 > -60], 10)), 1), p50=round(float(np.percentile(m400, 50)), 1), p90=round(float(np.percentile(m400, 90)), 1))
# ---- song: whole-track tempo, and the used window 6.862-31.862
song_full = dec(SONG, sr=22050).mean(1)
tempo, beats = librosa.beat.beat_track(y=song_full, sr=22050)
rep["song"] = dict(duration_s=round(len(song_full) / 22050, 2), tempo_bpm_librosa=round(float(np.atleast_1d(tempo)[0]), 1), film_beat_bpm=round(60 / 0.6105, 1))
w = dec(SONG, 6.862, 25.0, sr=22050); mono = w.mean(1); side = (w[:, 0] - w[:, 1]) / 2
H, P = librosa.effects.hpss(mono)
f0, vflag, vprob = librosa.pyin(H, fmin=80, fmax=600, sr=22050, frame_length=2048)
rep["song"]["window_voiced_frame_share"] = round(float(np.nanmean(vflag)), 3)
rep["song"]["window_side_to_mid_db"] = round(db(np.sqrt((side ** 2).mean())) - db(np.sqrt((mono ** 2).mean())), 1)
rep["song"]["window_harmonic_to_percussive_db"] = round(db(np.sqrt((H ** 2).mean())) - db(np.sqrt((P ** 2).mean())), 1)
# per-second voiced share (speech-like rhythm detection: voiced runs short and frequent)
vt = librosa.times_like(f0, sr=22050)
rep["song"]["voiced_share_per_2s"] = [round(float(np.nanmean(vflag[(vt >= s) & (vt < s + 2)])), 2) for s in range(0, 24, 2)]
runs = np.diff(np.concatenate([[0], vflag.astype(int), [0]])); starts = np.where(runs == 1)[0]; ends = np.where(runs == -1)[0]
rl = (ends - starts) * (512 / 22050)
rep["song"]["voiced_runs"] = dict(count=int(len(rl)), median_s=round(float(np.median(rl)), 3) if len(rl) else 0)
# ---- footage audio: loudness map over the whole 913 s and the windows the 2C mix used
fa = dec(FOOT, sr=16000).mean(1)
sec_rms = np.array([db(np.sqrt((fa[i * 16000:(i + 1) * 16000] ** 2).mean())) for i in range(len(fa) // 16000)])
rep["footage_audio"] = dict(duration_s=round(len(fa) / 16000, 1), rms_p10=round(float(np.percentile(sec_rms, 10)), 1), rms_p50=round(float(np.percentile(sec_rms, 50)), 1), rms_p90=round(float(np.percentile(sec_rms, 90)), 1))
# engine-tone pitch on 2C's bed windows (dominant harmonic peak 60-1200 Hz)
def peaks(t0, dur):
    x = dec(FOOT, t0, dur, sr=16000).mean(1); out = []
    for k in range(0, len(x) - 4096, 1600):
        s = np.abs(np.fft.rfft(x[k:k + 4096] * np.hanning(4096))); f = np.fft.rfftfreq(4096, 1 / 16000)
        m = (f > 60) & (f < 1200); out.append(round(float(f[m][np.argmax(s[m])]), 0))
    return out
rep["footage_audio"]["engine_peak_hz_2c_windows"] = {str(t): peaks(t, 2.0) for t in (665.30, 667.0, 720.9, 722.15, 112.6, 632.6)}
json.dump(rep, open("audit/p0_audit.json", "w"), indent=1)
# ---- figures
fig, ax = plt.subplots(6, 1, figsize=(16, 13), sharex=True, gridspec_kw=dict(height_ratios=[3, 1, 1, 1, 1, 1.2]))
S = librosa.amplitude_to_db(np.abs(librosa.stft(mix.mean(1), n_fft=2048, hop_length=256)), ref=np.max)
librosa.display.specshow(S, sr=SR, hop_length=256, x_axis="time", y_axis="log", ax=ax[0], cmap="magma", vmin=-80) if hasattr(librosa, "display") else None
import librosa.display as ld
ld.specshow(S, sr=SR, hop_length=256, x_axis="time", y_axis="log", ax=ax[0], cmap="magma", vmin=-80); ax[0].set_title("2C mix: spectrogram (log frequency) with section boundaries and the 48 designed events (white ticks)")
for t, _ in EV: ax[0].axvline(t, ymin=0.96, ymax=1, color="w", lw=0.8)
for k, n in enumerate(["music", "fx", "engine", "room"]):
    x = stems[n].mean(1); e = [db(np.sqrt((x[i:i + 4800] ** 2).mean())) for i in range(0, len(x) - 4800, 2400)]
    ax[k + 1].plot(np.arange(len(e)) * 0.05, e, lw=0.8, color=["#141414", "#E1063C", "#555", "#999"][k]); ax[k + 1].set_ylim(-70, 0); ax[k + 1].set_ylabel(n + "\ndBFS rms")
ax[5].plot(np.arange(len(m400)) * 0.1, m400, color="#141414", lw=1); ax[5].set_ylabel("mix 400 ms\nrms dBFS"); ax[5].set_ylim(-50, 0)
for a in ax:
    for _, s0, s1 in SEC: a.axvline(s0, color="#2a7", lw=0.7, ls="--")
for name, s0, s1 in SEC: ax[5].text((s0 + s1) / 2, -48, name, ha="center", fontsize=7)
ax[5].set_xlim(0, 25); ax[5].set_xlabel("reel seconds")
plt.tight_layout(); plt.savefig("audit/p0_mix_overview.png", dpi=110)
print(json.dumps(rep, indent=1)[:6000])
