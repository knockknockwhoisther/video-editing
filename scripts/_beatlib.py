#!/usr/bin/env python3
"""Beat-synced vertical hype reel, in the style of the reference event recap.

usage: edit.py FOOTAGE MUSIC OUT.mp4 [--len 25] [--music-start S] [--seed N]
       [--skip-head S] [--skip-tail S]
"""
import argparse, json, os, random, subprocess, shutil, sys
import numpy as np

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
SR = 22050


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("FAILED: " + " ".join(cmd) + "\n" + r.stderr[-3000:])
    return r


def probe_dur(p):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", p])
    return float(json.loads(r.stdout)["format"]["duration"])


# ---------------------------------------------------------------- audio
def load_audio(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32)


def onset_env(y, hop=512, n=2048):
    win = np.hanning(n).astype(np.float32)
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::hop] * win
    mag = np.log1p(10 * np.abs(np.fft.rfft(frames, axis=1)))
    flux = np.maximum(0, np.diff(mag, axis=0)).sum(axis=1)
    flux = np.concatenate([[0], flux])
    flux -= np.convolve(flux, np.ones(16) / 16, "same")  # local mean removal
    flux = np.maximum(flux, 0)
    return flux / (flux.max() + 1e-9), SR / hop


def track_beats(env, fr):
    # tempo by autocorrelation, weighted toward ~120 bpm
    ac = np.correlate(env, env, "full")[len(env) - 1:]
    lags = np.arange(len(ac))
    bpm = 60 * fr / np.maximum(lags, 1)
    ok = (bpm > 70) & (bpm < 190)
    w = np.exp(-0.5 * (np.log2(bpm / 120) / 0.9) ** 2)
    score = np.where(ok, ac * w, 0)
    period = int(np.argmax(score))
    # dynamic-programming beat tracker (Ellis 2007)
    n = len(env)
    cum = env.copy()
    back = -np.ones(n, int)
    pr = np.arange(-2 * period, -period // 2)
    txw = -100 * np.log(-pr / period) ** 2
    for i in range(n):
        idx = i + pr
        m = idx >= 0
        if not m.any():
            continue
        cand = cum[idx[m]] + txw[m] * 0.01
        j = int(np.argmax(cand))
        if cand[j] > 0:
            cum[i] = env[i] + cand[j]
            back[i] = idx[m][j]
    i = int(np.argmax(cum[-2 * period:])) + n - 2 * period
    beats = []
    while i >= 0:
        beats.append(i)
        i = back[i]
    return np.array(beats[::-1]) / fr, 60 * fr / period


def pick_window(y, env, fr, beats, length):
    hop_s = 1 / fr
    rms = np.sqrt(np.convolve(y ** 2, np.ones(SR // 2) / (SR // 2), "same"))[:: int(SR * hop_s)]
    m = min(len(rms), len(env))
    best, bt = -1, 0.0
    for b in beats:
        a, z = int(b * fr), int((b + length) * fr)
        if z >= m:
            break
        s = rms[a:z].mean() / (rms.max() + 1e-9) + 2.0 * env[a:z].mean() + 0.6 * env[a:a + 4].max()
        if s > best:
            best, bt = s, b
    return bt


# ---------------------------------------------------------------- footage
def shots(footage, dur, skip_head, skip_tail):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", footage, "-vf",
                        "scale=160:-2,select='gt(scene,0.30)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    cuts = [0.0]
    for line in r.stderr.splitlines():
        if "pts_time:" in line:
            cuts.append(float(line.split("pts_time:")[1].split()[0]))
    cuts.append(dur)
    out = []
    for a, b in zip(cuts, cuts[1:]):
        a2, b2 = a + 0.25, b - 0.25
        if b2 - a2 >= 0.9 and a2 > skip_head and b2 < dur - skip_tail:
            out.append((a2, b2))
    if len(out) < 8:  # very cutty source: fall back to evenly spaced 1 s windows
        lo, hi = skip_head, dur - skip_tail - 1.0
        out = [(t, t + 1.0) for t in np.linspace(lo, max(lo, hi), 40)]
    return out


def pick_sources(shotlist, n, rnd):
    """Spread picks over the whole video; one pick per shot where possible."""
    shotlist = sorted(shotlist)
    if len(shotlist) >= n:
        idx = np.linspace(0, len(shotlist) - 1, n).round().astype(int)
        chosen = [shotlist[i] for i in idx]
    else:
        chosen = [rnd.choice(shotlist) for _ in range(n)]
    rnd.shuffle(chosen)
    return chosen


class Subject:
    """Low-res greyscale proxy of the footage at 4 fps; finds where the sharp subject is."""
    PW = 320

    def __init__(self, footage):
        r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=width,height", "-of", "json", footage])
        st = json.loads(r.stdout)["streams"][0]
        self.ph = int(round(self.PW * st["height"] / st["width"] / 2)) * 2
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", footage, "-vf",
                              f"fps=4,scale={self.PW}:{self.ph},format=gray", "-f", "rawvideo", "-"],
                             capture_output=True).stdout
        self.fr = np.frombuffer(raw, np.uint8).reshape(-1, self.ph, self.PW).astype(np.float32)
        self.win = max(8, int(self.ph * 9 / 16 * 1.15))

    def at(self, t):
        """(cx fraction, score) for the 9:16 window with the most fine detail at time t."""
        im = self.fr[min(len(self.fr) - 1, int(t * 4))]
        lap = np.abs(4 * im[1:-1, 1:-1] - im[:-2, 1:-1] - im[2:, 1:-1] - im[1:-1, :-2] - im[1:-1, 2:])
        col = lap.sum(axis=0)
        col = np.convolve(col, np.ones(self.win), "valid")
        x = np.arange(len(col))
        centre_bias = 1 - 0.25 * np.abs((x + self.win / 2) / self.PW - 0.5)
        k = int(np.argmax(col * centre_bias))
        score = col[k] / (col.mean() + 1e-6)
        return (k + 1 + self.win / 2) / self.PW, float(score)


# ---------------------------------------------------------------- looks
GRADES = {
    "bw": "hue=s=0,eq=contrast=1.35:brightness=-0.03:gamma=0.95",
    "teal": "colorbalance=rs=-0.06:bs=0.08:rm=0.05:bm=-0.04:rh=0.10:gh=0.03:bh=-0.10,"
            "eq=contrast=1.18:saturation=0.80:gamma=0.97",
    "warm": "colorchannelmixer=rr=1.05:rg=0.05:gg=0.98:gb=0.02:bb=0.86,"
            "eq=contrast=1.12:saturation=0.70:brightness=0.02",
    "red": "colorbalance=rs=0.12:bs=-0.04:rm=0.06:bh=-0.06,eq=contrast=1.25:saturation=1.05",
}


def seg_filter(dur_f, look, zoom, shake, trans, rnd, cx=0.5):
    f = [f"fps={FPS}"]
    # cover-fill 9:16 with 15% headroom for zoom/shake, centred on the subject (cx = 0..1)
    cw, ch = int(W * 1.15) // 2 * 2, int(H * 1.15) // 2 * 2
    f.append(f"scale={cw}:{ch}:force_original_aspect_ratio=increase:flags=lanczos")
    ph = rnd.uniform(0, 6.28)
    amp = 22 if shake else 0
    f.append(f"crop={cw}:{ch}:'max(0,min(iw-ow,{cx:.4f}*iw-ow/2))':(ih-oh)/2")
    f.append("unsharp=5:5:0.7")
    zs = {"in": "1+0.10*on/{d}", "out": "1.10-0.10*on/{d}", "punch": "if(lt(on,4),1.18-0.045*on,1.0)",
          "none": "1.0"}[zoom].format(d=max(dur_f, 1))
    f.append(f"zoompan=z='{zs}':x='iw/2-iw/zoom/2+{amp}*sin(on*1.9+{ph:.2f})':"
             f"y='ih/2-ih/zoom/2+{amp}*cos(on*2.3+{ph:.2f})':d=1:s={W}x{H}:fps={FPS}")
    f.append(GRADES[look])
    f.append("vignette=PI/4.5")
    # transition in: flash / invert / whip blur on the first frames
    if trans == "flash":
        f.append("eq=brightness=0.55:contrast=0.55:enable='lt(n,2)'")
    elif trans == "invert":
        f.append("negate=enable='eq(n,0)'")
        f.append("eq=brightness=0.3:enable='eq(n,1)'")
    elif trans == "whip":
        f.append("gblur=sigma=45:sigmaV=0.5:enable='lt(n,3)'")
    elif trans == "burn":
        f.append("eq=brightness=0.35:saturation=1.6:enable='lt(n,3)',"
                 "colorbalance=rs=0.4:gs=0.15:bs=-0.3:enable='lt(n,3)'")
    f.append("setsar=1,format=yuv420p")
    return ",".join(f)


def render_seg(footage, src_t, dur_f, vf, out):
    if os.path.exists(out):
        return
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{src_t:.3f}", "-i", footage, "-frames:v", str(dur_f),
         "-vf", vf, "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out])


def render_endcard(dur_f, out):
    bg = os.path.join(HERE, "endcard_bg.png")
    logo = os.path.join(HERE, "logo_white.png")
    fc = (f"[1]scale=760:-1,format=rgba[l];"
          f"[0][l]overlay=(W-w)/2:700:format=auto,"
          f"zoompan=z='if(lt(on,8),1.25-0.03125*on,1.0+0.0012*(on-8))':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2'"
          f":d={dur_f}:s={W}x{H}:fps={FPS},"
          f"eq=brightness=0.8:contrast=0.4:enable='lt(n,2)',negate=enable='eq(n,5)',"
          f"vignette=PI/4.5,setsar=1,format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", bg, "-i", logo, "-filter_complex", fc,
         "-frames:v", str(dur_f), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", out])


# ---------------------------------------------------------------- plan
def build_plan(beats, length, rnd):
    """Return list of (start, end, kind) in reel time. kind: normal/stutter/end."""
    period = float(np.median(np.diff(beats)))
    end_start = max(b for b in beats if b <= length - 2.6)
    bounds = []
    sec_a = length * 0.32          # fast beat cuts
    sec_b = length * 0.52          # stutter section
    t_list = [0.0]
    for i, b in enumerate(beats):
        if b <= 0.05 or b >= end_start - 0.2:
            continue
        if b < sec_a:
            if rnd.random() < 0.8 or b - t_list[-1] > period * 1.5:
                t_list.append(b)
        elif b < sec_b:
            t_list.append(b - period / 2)
            t_list.append(b)
        else:
            if b - t_list[-1] >= period * 1.9 or rnd.random() < 0.35:
                t_list.append(b)
    t_list = sorted(set(round(t, 3) for t in t_list if t < end_start - 0.15))
    t_list.append(end_start)
    for a, z in zip(t_list, t_list[1:]):
        kind = "stutter" if sec_a <= a < sec_b else "normal"
        bounds.append((a, z, kind))
    bounds.append((end_start, length, "end"))
    return bounds, period


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("footage"); ap.add_argument("music"); ap.add_argument("out")
    ap.add_argument("--len", type=float, default=25.0)
    ap.add_argument("--music-start", type=float, default=None)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--skip-head", type=float, default=20)
    ap.add_argument("--skip-tail", type=float, default=30)
    ap.add_argument("--workdir", default=os.path.join(HERE, "segs"))
    ap.add_argument("--swap", default="", help="replace shots: '1=489.0,15=554' (segment no.=source seconds)")
    a = ap.parse_args()
    a.workdir = os.path.abspath(a.workdir)
    rnd = random.Random(a.seed)

    print("analysing music…", flush=True)
    y = load_audio(a.music)
    env, fr = onset_env(y)
    beats_all, bpm = track_beats(env, fr)
    ms = a.music_start if a.music_start is not None else pick_window(y, env, fr, beats_all, a.len)
    beats = beats_all[(beats_all >= ms) & (beats_all < ms + a.len)] - ms
    print(f"tempo ≈ {bpm:.1f} bpm, music window starts at {ms:.2f}s, {len(beats)} beats", flush=True)

    plan, period = build_plan(beats, a.len, rnd)

    print("finding shots in footage…", flush=True)
    fdur = probe_dur(a.footage)
    sl = shots(a.footage, fdur, a.skip_head, a.skip_tail)
    print(f"{len(sl)} usable shots", flush=True)
    n_normal = sum(1 for p in plan if p[2] == "normal")
    n_stut = sum(1 for p in plan if p[2] == "stutter")
    print("locating subjects…", flush=True)
    subj = Subject(a.footage)
    scored = [(sh, subj.at((sh[0] + sh[1]) / 2)[1]) for sh in sl]
    need_n = n_normal + (n_stut + 1) // 2
    if len(scored) > need_n * 1.6:
        cut = sorted(x[1] for x in scored)[int(len(scored) * 0.4)]
        sl = [sh for sh, sc in scored if sc >= cut]
    print(f"{len(sl)} shots after subject scoring", flush=True)
    srcs = pick_sources(sl, need_n, rnd)

    os.makedirs(a.workdir, exist_ok=True)
    swaps = {int(k): float(v) for k, v in (x.split("=") for x in a.swap.split(",") if x)}
    looks_cycle = ["teal", "bw", "warm", "teal", "red", "bw", "warm"]
    trans_cycle = ["flash", "whip", "none", "invert", "none", "burn", "whip", "none", "flash"]
    files, log = [], []
    frame_pos = 0
    si = 0
    stut_src = None
    for k, (s, e, kind) in enumerate(plan):
        f_end = int(round(e * FPS)); nf = f_end - frame_pos; frame_pos = f_end
        if nf <= 0:
            continue
        out = None
        if kind == "end":
            out = os.path.join(a.workdir, f"end_{nf}.mp4")
            render_endcard(nf, out)
            log.append((s, e, "END CARD"))
        else:
            if kind == "stutter" and stut_src is not None and k % 2 == 1:
                st, look = stut_src[0] + 0.12, stut_src[1]  # repeat previous shot, nudged
                trans = rnd.choice(["flash", "invert", "none"])
                zoom = "punch"
                stut_src = None
            else:
                a0, b0 = srcs[si % len(srcs)]; si += 1
                need = nf / FPS
                st = rnd.uniform(a0, max(a0, b0 - need))
                if k + 1 in swaps:
                    st = swaps[k + 1]
                look = looks_cycle[k % len(looks_cycle)]
                trans = trans_cycle[k % len(trans_cycle)] if k else "none"
                zoom = rnd.choice(["in", "out", "punch", "in"])
                stut_src = (st, look) if kind == "stutter" else None
            shake = rnd.random() < 0.55
            cx = subj.at(st + nf / FPS / 2)[0]
            vf = seg_filter(nf, look, zoom, shake, trans, rnd, cx)
            import hashlib
            key = hashlib.md5(f"{a.footage}|{st:.3f}|{nf}|{vf}".encode()).hexdigest()[:12]
            out = os.path.join(a.workdir, f"s_{key}.mp4")
            render_seg(a.footage, st, nf, vf, out)
            log.append((s, e, f"src {st:7.2f}s  cx {cx:.2f}  {look:5s} {zoom:5s} {trans}"))
        files.append(out)
        print(f"  [{len(files):2d}] {s:5.2f}-{e:5.2f}  {log[-1][2]}", flush=True)

    lst = os.path.join(a.workdir, "list.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{p}'\n" for p in files)

    print("final render…", flush=True)
    logo = os.path.join(HERE, "logo_white.png")
    fade = a.len - 1.2
    fc = (f"[0:v]noise=alls=12:allf=t,format=yuv420p[v0];"
          f"[1:v]scale=150:-1,format=rgba,colorchannelmixer=aa=0.9[lg];"
          f"[v0][lg]overlay=48:64:enable='lt(t,{plan[-1][0]:.3f})'[v];"
          f"[2:a]atrim=0:{a.len},afade=t=in:d=0.05,afade=t=out:st={fade}:d=1.2,"
          f"loudnorm=I=-14:TP=-1.0:LRA=11[a]")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", logo,
         "-ss", f"{ms:.3f}", "-i", a.music, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-t", f"{a.len}", "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-maxrate", "14M", "-bufsize", "28M", "-profile:v", "high", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", a.out])
    print("done:", a.out, flush=True)


if __name__ == "__main__":
    main()
