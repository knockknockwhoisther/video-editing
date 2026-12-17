"""Objective checks on a mix (I cannot listen): integrated loudness, true peak, short-term loudness range, silence
holes, and onset alignment of every designed event against spectral-flux onsets detected in the rendered audio.
python3 sound_check.py MIX.wav EVENTS.json [VIDEO.mp4]  -> prints a report (markdown)."""
import sys, json, subprocess
import numpy as np
from scipy.io import wavfile
from scipy import signal

sys.path.insert(0, "/home/user/superbike_project/concepts/_lib")


def load(p):
    sr, x = wavfile.read(p)
    x = x.astype(np.float32)
    if x.dtype != np.float32 or np.abs(x).max() > 2:
        x /= 32768.0
    return sr, x


def ffmpeg_loudness(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = r[r.rfind("Summary:"):]
    out = {}
    for key in ("I:", "LRA:", "Peak:"):
        i = tail.find(key)
        if i >= 0:
            out[key[:-1]] = float(tail[i + len(key):].split()[0])
    return out


def onsets(x, sr):
    m = x.mean(1) if x.ndim == 2 else x
    f, t, Z = signal.stft(m, sr, nperseg=1024, noverlap=1024 - 256)
    S = np.abs(Z)
    flux = np.maximum(0, np.diff(np.log1p(100 * S), axis=1)).sum(0)
    flux = (flux - signal.medfilt(flux, 31)).clip(0)
    pk, _ = signal.find_peaks(flux, height=np.percentile(flux, 92), distance=int(0.04 * sr / 256))
    return t[1:][pk]


def main(mix, events, video=None):
    sr, x = load(mix)
    L = ffmpeg_loudness(mix)
    ev = json.load(open(events))
    on = onsets(x, sr)
    print(f"## Objective sound checks: `{mix.split('/')[-1]}`\n")
    print(f"* Duration {len(x) / sr:.3f} s, {sr} Hz, {x.shape[1] if x.ndim == 2 else 1} ch")
    print(f"* Integrated loudness {L.get('I')} LUFS (target -14), loudness range {L.get('LRA')} LU, true peak {L.get('Peak')} dBTP (ceiling -2)")
    m = x.mean(1)
    win = int(0.05 * sr)
    rms = np.sqrt(np.convolve(m * m, np.ones(win) / win, "same"))
    db = 20 * np.log10(rms + 1e-9)
    holes = []
    quiet = db < -45
    i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) / sr > 0.08:
                holes.append((i / sr, j / sr))
            i = j
        else:
            i += 1
    print(f"* Near-silences (< -45 dBFS for > 80 ms): " + (", ".join(f"{a:.2f}-{b:.2f}" for a, b in holes) or "none"))
    print(f"* Detected onsets: {len(on)}\n")
    print("| t (s) | designed event | nearest onset | offset (ms) |\n|---|---|---|---|")
    offs = []
    for t, lab in ev:
        k = np.argmin(np.abs(on - t)) if len(on) else None
        if k is None:
            continue
        o = (on[k] - t) * 1000
        offs.append(abs(o))
        flag = "" if abs(o) <= 25 else (" (masked or soft)" if abs(o) > 60 else "")
        print(f"| {t:.3f} | {lab} | {on[k]:.3f} | {o:+.0f}{flag} |")
    offs = np.array(offs)
    print(f"\n{(offs <= 25).sum()} of {len(offs)} designed events have a detected onset within 25 ms "
          f"(STFT hop 5.3 ms); {(offs > 60).sum()} are not separately detectable (masked by music or deliberately soft).")
    if video:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration,start_time", "-of", "json", video],
                           capture_output=True, text=True).stdout
        print("\nStreams in the film: " + " · ".join(f"{s['codec_type']} start {s.get('start_time')} dur {s.get('duration')}"
                                                 for s in json.loads(r)["streams"]))


if __name__ == "__main__":
    main(*sys.argv[1:])
