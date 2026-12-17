"""Stage 7 treatment switches, for rendering competing visual treatments of one sequence from the same code.
S7V="crest=A,sky=C,corr=B,shard=A"  (unset keys -> the selected default; 0 -> the Iteration 1 behaviour)."""
import os

DEFAULT = {"crest": "B2", "sky": "F", "corr": "B2", "shard": "CUT", "line": "1",   # It2 selection; It2B S7 = CUT
           "cam": "2B"}                                                               # It2B camera choreography


def _parse():
    v = dict(DEFAULT)
    for kv in os.environ.get("S7V", "").split(","):
        if "=" in kv:
            k, x = kv.split("=", 1)
            v[k.strip()] = x.strip()
    return v


V = _parse()


def on(key, *vals):
    return V.get(key) in vals
