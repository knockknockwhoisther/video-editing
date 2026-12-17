"""Count the 2C mix's FX kinds inside the proof windows by instrumenting the unchanged builder. Read-only:
the regenerated mix is written to the scratchpad and discarded; nothing in the repo is written except the json."""
import os, sys, json, collections
os.environ["S7V"] = "p3=0"
ONE = "/home/user/video-editing/one_line"
sys.path.insert(0, os.path.join(ONE, "film7"))
import run7  # noqa
import numpy as np, cx, sound7
A = cx.A
KIND = {}
for name in ("whoosh", "riser", "reverse_impact", "sub_impact", "crack", "ping", "tick", "shutter"):
    f = getattr(A, name)
    def wrap(*a, _f=f, _n=name, **k):
        x = _f(*a, **k); KIND[id(x)] = _n; return x
    setattr(A, name, wrap)
LOG = []
_fx = cx.Sound.fx
def fx(self, t, x, db=0.0, *a, **k):
    LOG.append((float(t), KIND.get(id(x), "other"))); return _fx(self, t, x, db, *a, **k)
cx.Sound.fx = fx
cx.Sound.write = lambda self, path, **k: (0, 0)
try:
    sound7.build("/tmp/claude-0/s/636408174167/scratchpad/_count2c.wav")
except Exception as e:
    print("build stopped after fx placement:", type(e).__name__, e)
W = ((3.40, 7.40), (12.00, 14.40), (19.10, 23.90))
inw = [k for t, k in LOG if any(a <= t < b for a, b in W)]
res = dict(total_placements=len(LOG), in_proof_windows=dict(collections.Counter(inw)), whole_film=dict(collections.Counter(k for _, k in LOG)))
json.dump(res, open("/home/user/video-editing/one_line/stage7/iteration_03/phase4/audit/2c_fx_counts.json", "w"), indent=1)
print(json.dumps(res, indent=1))
