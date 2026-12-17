"""Render ONE LINE experiments.
python3 run.py a [b c d] [--stills] [--scale 1.0] [--n 12]"""
import os, sys, importlib, time
args = sys.argv[1:]
scale = "0.5"
if "--scale" in args:
    scale = args[args.index("--scale") + 1]
os.environ["CX_SCALE"] = scale
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "_lib")); sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import ol, cx  # noqa: E402

names = [a for a in args if a in ("a", "b", "c", "d")]
n_st = int(args[args.index("--n") + 1]) if "--n" in args else 12
for nm in names:
    m = importlib.import_module(f"exp_{nm}")
    out = os.path.join(HERE, "experiments", m.NAME)
    os.makedirs(os.path.join(HERE, "experiments"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "graphics"), exist_ok=True)
    if "--stills" in args:
        ts = [float(x) for x in args[args.index("--at") + 1].split(",")] if "--at" in args else np.linspace(0.1, m.DUR - 0.04, n_st)
        print(cx.stills(m.frame, ts, os.path.join(HERE, "graphics", f"{m.NAME}_stills.jpg"), cols=6))
        continue
    t0 = time.time()
    wav = os.path.join(HERE, "graphics", f"{m.NAME}.wav")
    print(nm, "audio", m.sound(wav))
    cx.render(m.frame, m.DUR, out + ".mp4", wav, grain_amt=getattr(m, "GRAIN", 0.02))
    print(nm, "rendered in", round(time.time() - t0, 1), "s")
