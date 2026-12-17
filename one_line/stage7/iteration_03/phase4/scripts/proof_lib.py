"""ONE LINE - Phase 4 proof engine (shared by directions A, B and C).

Everything is designed on the 25.000 s reel timeline of the approved baseline picture, at 48 kHz in 32-bit float.
The proof reel is then excerpted from that timeline:

    proof 0.00-4.00   <- reel  3.40-7.40   (opening tail, DROP, THE FOLD)
    proof 4.00-4.40      black slug (tails ring out here)
    proof 4.40-6.80   <- reel 12.00-14.40  (corridor tail, TIME RELIEF, whip, THROTTLE head)
    proof 6.80-7.20      black slug
    proof 7.20-12.00  <- reel 19.10-23.90  (S7 THE CUT, LOCK, slate)

Read-only on every input. Writes only inside phase4/.
"""
import json, os, subprocess, hashlib
from fractions import Fraction
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly, lfilter

SR = 48000
DUR = 25.0
ROOT = "/home/user/video-editing/"
P4 = ROOT + "one_line/stage7/iteration_03/phase4/"
BASELINE = ROOT + "one_line/stage7/iteration_03/phase3_camera/renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4"
FOOTAGE = ROOT + "source/footage/superbike_footage_640x268.mp4"
SONG = ROOT + "source/audio/gangsta_gangsta.mp3"
EL = P4 + "sources/elevenlabs/"
FONT = ROOT + "graphics/fonts/IBMPlexMono-Regular.ttf"

# ---- picture timeline (reel seconds), from film7/tl.py and the 2C events file -------------------------------
BEAT = 0.6105
M0 = 6.862                      # reel 0 = song 6.862 s (2C music map)
b = lambda k: 0.611 + (k - 1) * BEAT
DROP, SEAM_23, PORTAL, SEAM_45, SEAM_56, SEAM_67, LOCK = 4.884, 7.326, 9.768, 12.821, 17.094, 18.926, 21.978
FOLD_UP, WALL = 5.40, 6.47
LETTERS = (5.34, 5.41, 5.48)
TR0, TR1 = 12.30, 13.70         # TIME RELIEF warp
LINE_TOP = 12.498
SLATS = (12.55, 12.581, 12.611, 12.641, 12.671, 12.703, 12.737)
CORNERS = (12.938, 12.962, 13.006, 13.032, 13.08, 13.108, 13.143, 13.167, 13.199, 13.215, 13.242, 13.305)
CATCH = 13.20
THROTTLE = 13.95
CUTS = (19.231, 19.536, 19.689, 19.994, 20.146, 20.604)   # cut 6 = the spine / RELEASE
PIECES = ((20.684, "B", -0.55), (20.744, "D", 0.55), (20.804, "C", -0.25), (20.864, "A", 0.25))
INK = (21.215, 21.335, 21.455, 21.575)
SLATE_TICK = LOCK + 1.05
LINE_EXIT = 24.80

WINDOWS = ((3.40, 7.40), (12.00, 14.40), (19.10, 23.90))
SLUG = 0.40
TAIL = 0.38                     # how far a part's sound may ring into the following slug


# ---- io -------------------------------------------------------------------------------------------------------
def load(path, t0=None, dur=None):
    """Decode any file to float32 stereo at 48 kHz."""
    a = ["ffmpeg", "-v", "error"] + (["-ss", f"{t0:.4f}"] if t0 is not None else []) + (["-t", f"{dur:.4f}"] if dur else [])
    a += ["-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return x.copy()


def el(name, t0=0.0, t1=None):
    x = load(EL + name + ".mp3")
    i0 = int(t0 * SR); i1 = len(x) if t1 is None else int(t1 * SR)
    return x[i0:i1].copy()


def write(path, x, bits=32):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if bits == 32:
        wavfile.write(path, SR, x.astype(np.float32))
    else:
        wavfile.write(path, SR, np.round(np.clip(x, -1, 1 - 1 / 32768) * 32767).astype(np.int16))


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


# ---- basic dsp ----------------------------------------------------------------------------------------------
db = lambda d: 10 ** (d / 20)
def todb(x): return 20 * np.log10(max(float(x), 1e-12))


def mono(x):
    return x.mean(1) if x.ndim == 2 else x


def st(x, pan=0.0):
    """mono -> stereo with an equal-power pan (-1..1); stereo is returned unchanged."""
    if x.ndim == 2:
        return x
    th = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(th), x * np.sin(th)], 1).astype(np.float32)


def pan_moving(x, p0, p1):
    x = mono(x); p = np.linspace(p0, p1, len(x)); th = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(th), x * np.sin(th)], 1).astype(np.float32)


def width(x, w):
    """stereo width: 0 = mono, 1 = unchanged, >1 wider."""
    m = (x[:, 0] + x[:, 1]) / 2; s = (x[:, 0] - x[:, 1]) / 2 * w
    return np.stack([m + s, m - s], 1)


def fade(x, fin=0.005, fout=0.005):
    x = x.copy(); n = len(x)
    a = min(int(fin * SR), n); bb = min(int(fout * SR), n)
    if a: x[:a] *= np.linspace(0, 1, a)[:, None] if x.ndim == 2 else np.linspace(0, 1, a)
    if bb: x[n - bb:] *= np.linspace(1, 0, bb)[:, None] if x.ndim == 2 else np.linspace(1, 0, bb)
    return x


def envelope(n, pts):
    """piecewise-linear gain from [(t, dB), ...] over n samples (t relative to the clip)."""
    t = np.arange(n) / SR
    T = [p[0] for p in pts]; G = [db(p[1]) for p in pts]
    return np.interp(t, T, G).astype(np.float32)


def filt(x, kind, f, order=2):
    sos = butter(order, f, btype=kind, fs=SR, output="sos")
    return sosfilt(sos, x, axis=0).astype(np.float32)


def resample(x, ratio):
    """speed AND pitch by `ratio` (2.0 = an octave up, half as long)."""
    fr = Fraction(1 / ratio).limit_denominator(400)
    return resample_poly(x, fr.numerator, fr.denominator, axis=0).astype(np.float32)


def varispeed(x, rate):
    """tape-style variable speed. rate: array, one value per OUTPUT sample. Returns the output and the read
    positions (in input seconds) so a caller can check where the playhead ended."""
    pos = np.concatenate([[0.0], np.cumsum(rate[:-1])])
    pos = np.clip(pos, 0, len(x) - 2)
    i = pos.astype(int); fr = (pos - i)[:, None]
    y = x[i] * (1 - fr) + x[i + 1] * fr
    return y.astype(np.float32), pos / SR


def comb_bank(x, freqs, fb=0.993, damp_hz=3500, gains=None, t60=None):
    """A bank of tuned feedback combs (resonators). Fed with noise-like material (an engine, paper) it rings at
    the chosen pitches: the material is 'played' as a chord."""
    x = mono(x).astype(np.float64); out = np.zeros_like(x)
    for k, f in enumerate(freqs):
        D = max(2, int(round(SR / f)))
        g = fb if t60 is None else 10 ** (-3 * D / (SR * t60))     # t60: same ring time for every pitch
        a = np.zeros(D + 1); a[0] = 1; a[D] = -g
        y = lfilter([1.0], a, x)
        out += y * (1 if gains is None else gains[k])
    out = filt(out, "lowpass", damp_hz)
    return (out / (len(freqs) ** 0.5)).astype(np.float32)


def ir(rt60=1.8, pre=0.012, bright=6000, seed=1, er=True):
    """Synthetic stereo room impulse response: early reflections + exponentially decaying decorrelated noise
    whose high frequencies die faster (frequency-dependent decay)."""
    rng = np.random.default_rng(seed); n = int((rt60 * 1.2 + pre) * SR)
    t = np.arange(n) / SR
    out = np.zeros((n, 2), np.float32)
    for c in range(2):
        nz = rng.standard_normal(n).astype(np.float32)
        lo = filt(nz, "lowpass", 900); hi = nz - lo
        dec_lo = np.exp(-6.91 * t / rt60); dec_hi = np.exp(-6.91 * t / (rt60 * 0.45))
        tail = filt(lo * dec_lo + hi * dec_hi, "lowpass", bright)
        tail[: int(pre * SR)] = 0
        out[:, c] = tail
        if er:
            for k in range(7):
                d = int((pre * 0.4 + rng.uniform(0.002, pre * 1.6)) * SR)
                out[d, c] += rng.uniform(0.25, 0.6) * rng.choice([-1, 1])
    return out / np.sqrt((out ** 2).sum() / 2)


def reverb(x, h, wet=0.25, dry=1.0):
    x = st(x); y = np.zeros((len(x) + len(h) - 1, 2), np.float32)
    for c in range(2):
        y[:, c] = fftconvolve(x[:, c], h[:, c])
    out = np.zeros_like(y); out[: len(x)] = x * dry
    return (out + y * wet).astype(np.float32)


def grain_train(grain, times, gains=None, pans=None, pitches=None):
    """Retrigger one short grain at arbitrary times (seconds, relative). Returns a stereo buffer."""
    end = max(times) + len(grain) / SR * 4 + 0.05
    out = np.zeros((int(end * SR) + 1, 2), np.float32)
    for k, t in enumerate(times):
        g = grain if pitches is None else resample(grain, pitches[k])
        g = st(mono(g), 0 if pans is None else pans[k]) * (1 if gains is None else gains[k])
        i = int(t * SR); out[i:i + len(g)] += g[: len(out) - i]
    return out


class Timeline:
    """Named buses on the 25 s reel timeline. place() adds a clip at a reel time."""
    def __init__(self, buses):
        self.b = {k: np.zeros((int(DUR * SR) + SR * 3, 2), np.float32) for k in buses}
        self.log = []

    def place(self, bus, x, t, gain_db=0.0, pan=None, note=""):
        x = st(x, 0.0 if pan is None else pan) if (x.ndim == 1 or pan is not None) else x
        if x.ndim == 2 and pan is not None and False:
            pass
        i = int(round(t * SR)); g = db(gain_db)
        if i < 0:
            x = x[-i:]; i = 0
        n = min(len(x), len(self.b[bus]) - i)
        self.b[bus][i:i + n] += x[:n] * g
        if note:
            self.log.append(dict(t=round(t, 3), bus=bus, gain_db=gain_db, dur=round(len(x) / SR, 3), what=note))

    def mix(self, gains=None):
        n = int(DUR * SR)
        out = np.zeros((n, 2), np.float32)
        for k, x in self.b.items():
            out += x[:n] * db((gains or {}).get(k, 0.0))
        return out


# ---- master chain (proof only; NOT a final master) ------------------------------------------------------------
def true_peak(x):
    up = resample_poly(x, 4, 1, axis=0)
    return todb(np.abs(up).max())


def master(x, ceiling_db=-1.0):
    """Documented proof master: (1) 20 Hz 2nd-order high-pass (DC / sub-rumble guard);
    (2) 4x-oversampled look-ahead peak limiter, ceiling -1.0 dBTP, 2 ms look-ahead, 120 ms release.
    No compression, no EQ, no loudness normalisation. Returns (y, stats)."""
    y = sosfilt(butter(2, 20, "highpass", fs=SR, output="sos"), x, axis=0).astype(np.float32)
    ceil = db(ceiling_db - 0.15)
    up = np.abs(resample_poly(y, 4, 1, axis=0)).reshape(-1, 4, 2).max(axis=(1, 2))
    need = np.minimum(1.0, ceil / np.maximum(up, 1e-9))
    la = int(0.002 * SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = minimum_filter1d(need, size=2 * la + 1, origin=0)
    g = np.concatenate([g[la:], np.ones(la)])               # look ahead
    rel = np.exp(-1 / (0.120 * SR)); sm = np.empty_like(g); s = 1.0
    for i in range(len(g)):
        s = g[i] if g[i] < s else g[i] + (s - g[i]) * rel
        sm[i] = s
    sm = uniform_filter1d(sm, la)                            # attack smoothing inside the look-ahead window
    sm = np.minimum(sm, minimum_filter1d(need, size=2 * la + 1))
    yy = (y * sm[:, None]).astype(np.float32)
    k = 0
    while true_peak(yy) > ceiling_db and k < 6:              # safety trim if oversampled peaks remain
        yy *= db(-0.1); k += 1
    gr = 20 * np.log10(np.maximum(sm, 1e-9))
    win = int(0.01 * SR); grw = gr[: len(gr) // win * win].reshape(-1, win).min(1)
    stats = dict(chain="HPF 20 Hz (2nd order) -> 4x-oversampled look-ahead peak limiter, ceiling -1.0 dBTP, 2 ms look-ahead, 120 ms release; no compression, no EQ, no loudness target",
                 max_gain_reduction_db=round(float(gr.min()), 2),
                 windows_over_0p5db_pct=round(float((grw < -0.5).mean() * 100), 2),
                 safety_trim_db=round(-0.1 * k, 2))
    return yy, stats


def measure(x):
    import pyloudnorm as pyln
    m = pyln.Meter(SR)
    try:
        L = m.integrated_loudness(x.astype(np.float64))
    except Exception:
        L = float("nan")
    rms400 = [todb(np.sqrt((x[i:i + int(.4 * SR)] ** 2).mean())) for i in range(0, len(x) - int(.4 * SR), int(.1 * SR))]
    r = np.array(rms400); act = r[r > -70]
    return dict(integrated_lufs=round(L, 1), sample_peak_dbfs=round(todb(np.abs(x).max()), 2), true_peak_dbtp=round(true_peak(x), 2),
                rms400_p10=round(float(np.percentile(act, 10)), 1) if len(act) else None,
                rms400_p90=round(float(np.percentile(act, 90)), 1) if len(act) else None,
                dynamic_spread_db=round(float(np.percentile(act, 95) - np.percentile(act, 5)), 1) if len(act) else None)


# ---- proof assembly --------------------------------------------------------------------------------------------
def proof_audio(tl_mix):
    """Excerpt the three windows of a 25 s timeline into the 12.0 s proof. Each part fades in over 15 ms and may
    ring TAIL seconds into the following slug (faded)."""
    parts = []
    for k, (a, bb) in enumerate(WINDOWS):
        last = k == len(WINDOWS) - 1
        ext = 0.0 if last else TAIL
        seg = tl_mix[int(a * SR): int((bb + ext) * SR)].copy()
        seg = fade(seg, 0.015, 0.0)
        if not last:
            nt = int(ext * SR); seg[-nt:] *= np.linspace(1, 0, nt)[:, None] ** 1.5
            pad = np.zeros((int((bb - a + SLUG) * SR), 2), np.float32); pad[: len(seg)] = seg[: len(pad)]
            seg = pad
        else:
            seg = fade(seg, 0.0, 0.25)
        parts.append(seg)
    return np.concatenate(parts).astype(np.float32)


def proof_video(wav_path, out_mp4, tag):
    """Cut the three windows from the approved baseline picture, join them with 0.4 s black slugs that name the
    next in-point, and mux the proof audio (AAC 320k). The baseline file is only read."""
    (a1, b1), (a2, b2), (a3, b3) = WINDOWS
    font = FONT.replace(":", "\\:")
    dt = lambda txt: (f"drawtext=fontfile='{font}':text='{txt}':fontcolor=0x8a8a8a:fontsize=30:"
                      f"x=(w-text_w)/2:y=(h-text_h)/2")
    fc = (f"[0:v]trim={a1}:{b1},setpts=PTS-STARTPTS[v1];"
          f"[0:v]trim={a2}:{b2},setpts=PTS-STARTPTS[v2];"
          f"[0:v]trim={a3}:{b3},setpts=PTS-STARTPTS[v3];"
          f"color=c=black:s=1080x1920:r=30:d={SLUG},{dt(f'{tag}  ·  reel {a2:05.2f}')},format=yuv420p[s1];"
          f"color=c=black:s=1080x1920:r=30:d={SLUG},{dt(f'{tag}  ·  reel {a3:05.2f}')},format=yuv420p[s2];"
          f"[v1][s1][v2][s2][v3]concat=n=5:v=1:a=0,format=yuv420p[v]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", BASELINE, "-i", wav_path, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out_mp4]
    subprocess.run(cmd, check=True)


def run_direction(name, tl, gains, notes, outdir):
    """Shared export: timeline-aligned pre-master (25 s, the built windows only), proof pre-master, proof
    post-master, proof MP4, json report."""
    os.makedirs(outdir, exist_ok=True)
    full = tl.mix(gains)
    # silence outside the designed windows (+ tails), so the 25 s file shows exactly what was built
    keep = np.zeros(len(full), bool)
    for a, bb in WINDOWS:
        keep[int((a - 0.6) * SR): int((bb + 1.2) * SR)] = True
    full[~keep] = 0
    tag = name.split("_")[-1]
    p_tl = f"{outdir}/ONE_LINE_P4_{name}_TIMELINE25s_PREMASTER_f32.wav"
    p_pre = f"{outdir}/ONE_LINE_P4_{name}_PROOF_PREMASTER_f32.wav"
    p_post = f"{outdir}/ONE_LINE_P4_{name}_PROOF_POSTMASTER_f32.wav"
    p_mp4 = f"{outdir}/ONE_LINE_P4_{name}_PROOF_1080x1920.mp4"
    write(p_tl, full)
    pre = proof_audio(full)
    write(p_pre, pre)
    post, mstats = master(pre)
    write(p_post, post)
    proof_video(p_post, p_mp4, f"DIRECTION {tag}")
    # section-level dynamics of the proof
    secs = [("P1 3.40-4.88 opening tail", 0.0, 1.48), ("P1 4.88-5.40 DROP", 1.48, 2.0), ("P1 5.40-7.40 FOLD", 2.0, 4.0),
            ("P2 12.00-12.30 corridor", 4.4, 4.7), ("P2 12.30-13.70 TIME RELIEF", 4.7, 6.1), ("P2 13.70-14.40 whip/THROTTLE", 6.1, 6.8),
            ("P3 19.10-20.60 cuts 1-5", 7.2, 8.7), ("P3 20.60-21.98 spine/pieces/ink", 8.7, 10.08), ("P3 21.98-23.90 LOCK/slate", 10.08, 12.0)]
    sec = []
    for nm, a, bb in secs:
        s = post[int(a * SR): int(bb * SR)]
        sec.append(dict(section=nm, rms_dbfs=round(todb(np.sqrt((s ** 2).mean())), 1), peak_dbfs=round(todb(np.abs(s).max()), 1)))
    rep = dict(direction=name, files={os.path.basename(p): md5(p) for p in (p_tl, p_pre, p_post, p_mp4)},
               bus_gains_db=gains, premaster=measure(pre), postmaster=measure(post), master=mstats,
               sections_postmaster=sec, timeline_events=tl.log, notes=notes,
               proof_map=dict(windows=WINDOWS, slug_s=SLUG, tail_s=TAIL, proof_duration_s=round(len(post) / SR, 3)))
    json.dump(rep, open(f"{outdir}/report_{name}.json", "w"), indent=1)
    return rep


def norm_rms(x, target_db=-20.0):
    """level-match a SOURCE clip before placement (not a stem / bus normalisation)."""
    r = np.sqrt((x ** 2).mean()); return (x * db(target_db) / max(r, 1e-9)).astype(np.float32)


def granular_sustain(src, dur, ratio_fn, grain=0.11, seed=0, region=None, jitter=0.4):
    """Hold a recorded sound indefinitely at a controllable pitch: Hann grains (50% overlap) read from random
    positions inside `region` of `src`, each resampled by ratio_fn(t) (t = output seconds). Duration is
    independent of pitch. Used to sustain a real engine at any rpm without looping artefacts."""
    rng = np.random.default_rng(seed); s = mono(src)
    a = 0 if region is None else int(region[0] * SR); bb = len(s) if region is None else int(region[1] * SR)
    G = int(grain * SR); hop = G // 2; n = int(dur * SR) + G
    out = np.zeros(n, np.float32); w = np.hanning(G).astype(np.float32)
    for i in range(0, n - G, hop):
        r = float(ratio_fn(i / SR)); L = int(G * r) + 4
        p = int(rng.uniform(a, max(a + 1, bb - L)))
        g = s[p:p + L]
        g = np.interp(np.arange(G) * r, np.arange(len(g)), g).astype(np.float32)
        out[i:i + G] += g * w
    return out[: int(dur * SR)]
