"""Build the 25 s soundtrack: music window + footage engine audio + synthesised SFX, per the EDL.
Writes previews/soundtrack_v1.wav (48 kHz stereo), normalised to about -14 LUFS integrated with a true-peak-safe limiter.
Usage: python3 scripts/06_audio_mix.py [out.wav]"""
import os, sys, subprocess, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sb import audio as A
from sb.core import ROOT

DUR = 25.0
DROP, BEAT = 1.221, 0.6105
MUSIC_IN = 10.525          # song time at reel 0 (drop at song 11.746 -> reel 1.221)
STOP = DROP + 36 * BEAT    # 23.199: logo slam, music hard stop


def b(k):
    return DROP + BEAT * k


def build():
    m = A.Mix(DUR)
    # ---------------------------------------------------- music
    mus = A.load(A.MUSIC, MUSIC_IN, DUR)
    pre = int(DROP * A.SR)
    mus[:pre] *= 10 ** (-7 / 20)              # pre-drop held back so the drop lands
    m.add("music", 0.0, A.fades(mus, 0.01, 0.0))
    m.lowpass_window("music", b(26), b(27), f=380)   # 5.5 the crash "breath": one beat under water
    m.cut_after("music", STOP)                       # 6.4 hard stop on the logo slam

    # ---------------------------------------------------- engine audio from the footage (sync sound)
    eng = [  # (reel t, source t, dur, gain dB)
        (0.000, 269.20, 1.25, -9),    # 1.1 grid idle under the strobe
        (DROP, 279.45, 1.30, -3),     # 2.1/2.2 launch roar
        (b(2), 281.00, 0.75, -4),     # 2.3 doppler pass through the zoom
        (b(11), 650.00, 0.62, -4),    # 3.6 side fly-by doppler
        (b(12), 101.50, 2.44, -12),   # 4.1 rain hiss under the triptych
        (b(22), 510.05, 0.30, -5),    # 5.2 fly-by burst: two passes
        (b(22) + 14 / 30, 754.15, 0.30, -5),
        (b(26), 769.95, 0.62, -3),    # 5.5 crash: tyre scrape / impact
    ]
    for t, st, d, g in eng:
        m.add("eng", t, A.footage(st, d, fade=0.02), g)

    # ---------------------------------------------------- designed SFX
    m.add("fx", 0.0, A.riser(DROP - 0.05), -10)                         # 1.x riser to the drop
    for t in (5 / 30, 23 / 30):                                          # 1.2 / 1.6 shutter ticks on the hands
        m.add("fx", t, A.shutter(), -14)
    r = A.reverse_impact(0.7); m.add("fx", DROP - len(r) / A.SR, r, -8)  # 1.8 into the drop
    m.add("fx", DROP, A.sub_impact(1.6), -4)                            # 2.1 sub impact on the drop
    m.add("fx", b(2) - 0.08, A.whoosh(0.5, seed=11), -9)                # 2.3 zoom-through
    m.add("fx", b(6) + 10 / 30, A.shutter(seed=21), -12)                # 3.2 freeze on the flame
    m.add("fx", b(6) + 10 / 30, A.crack(0.3), -11)                      #     backfire crack
    m.add("fx", b(8) - 0.05, A.whoosh(0.42, seed=31, pan_from=-0.8, pan_to=0.6), -10)  # 3.4 shard wipe
    m.add("fx", b(18), A.shutter(seed=41), -10)                         # 4.3 hero freeze
    m.add("fx", b(19) - 0.06, A.whoosh(0.5, seed=42, pan_from=0.5, pan_to=-0.5), -10)  # release zoom
    m.add("fx", b(20), A.sub_impact(1.1, f0=80, f1=38, seed=51), -9)    # 5.1 NO (light)
    m.add("fx", b(25) - 0.04, A.whoosh(0.55, seed=61, pan_from=-0.9, pan_to=0.9), -8)  # 5.4 whip
    m.add("fx", b(26) + 0.30, A.crack(0.32, seed=71), -6)               # 5.5 crash freeze: distortion crack
    m.add("fx", b(27), A.sub_impact(0.9, f0=110, f1=45, seed=75), -7)   # 5.6 music slams back
    r = A.reverse_impact(0.9, seed=81); m.add("fx", b(32) - len(r) / A.SR, r, -7)  # 5.8 into the ending
    for i, t in enumerate((b(32), b(32) + BEAT / 2, b(33), b(33) + BEAT / 2)):     # 6.1 metallic lock ticks
        m.add("fx", t, A.ping(0.5, f=1760 * (1.0, 1.122, 1.26, 1.335)[i], seed=90 + i, pan=(-0.4, 0.4, -0.2, 0.2)[i]), -11)
    m.add("fx", b(35), A.riser(STOP - b(35), seed=95), -9)             # 6.3 riser into the slam
    m.add("fx", STOP, A.sub_impact(1.8, seed=99), -2)                   # 6.4 slam, tail rings to 25.0
    return m


def lufs(path):
    out = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", out)[-1])
    return i, tp


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "previews", "soundtrack_v1.wav")
    m = build()
    gains = {"music": -1.0, "fx": 0.0, "eng": 0.0}
    target = -14.0
    trim = 0.0
    for _ in range(3):
        mixed = m.render({k: v + trim for k, v in gains.items()})
        A.write_wav(out, mixed)
        i, tp = lufs(out)
        print(f"integrated {i:.1f} LUFS, true peak {tp:.1f} dBTP (trim {trim:+.1f} dB)")
        if abs(i - target) < 0.4:
            break
        trim += target - i
    print("wrote", out)


if __name__ == "__main__":
    main()
