import numpy as np, sys
sys.path.insert(0, '/home/user/video-editing/should_not_exist/common'); import sx
T0 = 100.79; N = 557
P = np.load('/home/user/video-editing/should_not_exist/variable_area/build/profiles.npz'); PR = {int(k): P[k] for k in P.files}
SHOTS = [(27, 108, 466, 0.70), (108, 217, 1116, 0.27), (217, 326, 430, 0.32), (326, 435, 1200, 0.37), (435, 543, 1026, 0.65)]
def shot(n):
    for a, b, s0, sp in SHOTS:
        if a <= n < b: return a, b, s0 + (n - a) * sp
    return None
FLAT = np.full(1920, 0.34)
def profile(n):
    s = shot(n)
    if s is None or s[0] == 435: return FLAT
    a, b, sf = s; f0 = int(sf); f1 = f0 + 1; w = sf - f0
    p0 = PR.get(f0, FLAT); p1 = PR.get(f1, p0); return p0 * (1 - w) + p1 * w
def x_to_hz(x): return 40 * (16000 / 40) ** (np.asarray(x) / 1919)
