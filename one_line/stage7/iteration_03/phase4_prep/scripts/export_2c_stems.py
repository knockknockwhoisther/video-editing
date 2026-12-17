"""Export the 2C mix (one_line_2c_mix.wav) as four stems: MUSIC, FX (without room tone), ENGINE, ROOM TONE.

Runs the unchanged 2C mix builder (film7/sound7.py) with the Phase 3 camera off (S7V=p3=0, the 2C picture clock the
mix was timed to), into a NEW file, and keeps each bus at the exact gain the loudness loop chose.  Nothing existing is
overwritten.  Stems = bus x final gain x the same 10 ms end fade, 32-bit float, 48 kHz stereo, BEFORE the master chain
(look-ahead peak limiter + -2 dBTP true-peak limiter), which acts on the sum only.

  python3 export_2c_stems.py OUTDIR"""
import os, sys, json
os.environ["S7V"] = "p3=0"
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True)
ONE = "/home/user/superbike_project/one_line"
sys.argv = ["run7", "--scale", "0.25", "--iter", "scratch"]
sys.path.insert(0, os.path.join(ONE, "film7"))
import run7  # noqa: sets up the engine paths exactly as the renders do
import numpy as np, cx, sound7, tl
A = cx.A
CAP = {}
ROOM_T, ROOM_DB = tl.LOCK + 0.05, -26.0

_fx = cx.Sound.fx
def fx(self, t, x, db=0.0):
    if abs(t - ROOM_T) < 1e-9 and db == ROOM_DB:          # the S8 room tone (sound7.py, 'the stillness has air')
        self._room = getattr(self, "_room", None)
        m = A.Mix(self.dur); m.add("fx", t, x, db); self._room = m.bus["fx"].copy()
    _fx(self, t, x, db)
cx.Sound.fx = fx

def write(self, path, target=-14.0, music_env=None, prep=None):   # cx.Sound.write, unchanged, plus capture
    mus = self.music.copy()
    if music_env is not None:
        tt = np.arange(len(mus)) / A.SR
        mus *= np.asarray(music_env(tt), np.float32)[:, None]
    self.m.bus["music"][:] = 0
    self.m.add("music", 0, mus)
    if prep:
        prep(self.m)
    trim = 0.0
    for _ in range(3):
        g = {"music": self.music_db + trim, "fx": trim, "eng": trim}
        x = self.m.render(g)
        n = len(x); k = int(0.01 * A.SR)
        x[-k:] *= np.linspace(1, 0, k)[:, None]
        x = cx.tp_limit(x)
        A.write_wav(path, x)
        i, tp = cx.lufs(path)
        if abs(i - target) < 0.5:
            break
        trim += target - i
    CAP.update(bus={b: v.copy() for b, v in self.m.bus.items()}, gains=g, room=self._room, k=k, render=self.m.render)
    return i, tp
cx.Sound.write = write

regen = os.path.join(OUT, "_regenerated_2c_mix_check.wav")
i, tp = sound7.build(regen)

def stem(a, db):
    y = (a * 10 ** (db / 20)).astype(np.float32)
    y[-CAP["k"]:] *= np.linspace(1, 0, CAP["k"])[:, None]
    return y
g = CAP["gains"]
fx_all = CAP["bus"]["fx"]; room = CAP["room"]
stems = {"ONE_LINE_2C_STEM_1_MUSIC.wav": stem(CAP["bus"]["music"], g["music"]),
         "ONE_LINE_2C_STEM_2_FX.wav": stem(fx_all - room, g["fx"]),
         "ONE_LINE_2C_STEM_3_ENGINE.wav": stem(CAP["bus"]["eng"], g["eng"]),
         "ONE_LINE_2C_STEM_4_ROOMTONE.wav": stem(room, g["fx"])}
from scipy.io import wavfile
for n, y in stems.items():
    wavfile.write(os.path.join(OUT, n), A.SR, y.astype(np.float32))      # IEEE float 32-bit
json.dump(dict(gains_db=g, regenerated_integrated_lufs=i, regenerated_true_peak=tp), open(os.path.join(OUT, "_export_params.json"), "w"), indent=1)
print("gains", g, "regen", i, tp)
