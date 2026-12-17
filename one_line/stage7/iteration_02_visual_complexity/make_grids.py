"""Iteration 2 comparison grids: Original | Iteration 1 | treatments, per area, plus frame sheets.
python3 stage7/iteration_02_visual_complexity/make_grids.py [area ...]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.argv = [sys.argv[0], "noop", "--iter", "iteration_02_visual_complexity"] + sys.argv[1:]
sys.path.insert(0, os.path.join(ROOT, "film7"))
import run7  # noqa: E402

R1 = os.path.join(ROOT, "stage7", "iteration_01_sophistication", "renders")
R2 = os.path.join(HERE, "renders")
FINAL = run7.FINAL


def r2(n):
    return os.path.join(R2, f"{n}.mp4")


AREAS = {
    "G1_sky": (5.9, 8.4, [("ORIGINAL", FINAL, None), ("ITER 1", f"{R1}/M2_floor_revised.mp4", 5.9),
                          ("IT2 A: MONUMENTS+SUN", r2("sky_A"), 5.9), ("IT2 C: PRINTED", r2("sky_C"), 5.9),
                          ("IT2 D: THE FOLD", r2("sky_D3"), 4.9)],
               [6.2, 6.9, 7.6, 8.2]),
    "G2_corridor": (9.9, 12.6, [("ORIGINAL", FINAL, None), ("ITER 1", f"{R1}/M3_corridor_revised.mp4", 9.9),
                                ("IT2 A: PANEL LIGHT", r2("corr_A"), 9.9), ("IT2 B: LINE IS LIGHT", r2("corr_B"), 9.9),
                                ("IT2 B2: RESTRAINED", r2("corr_B2"), 9.9),
                                ("IT2 C: A+B", r2("corr_C"), 9.9)],
                    [10.2, 10.9, 11.6, 12.3]),
    "G3_crest": (12.3, 13.6, [("ORIGINAL", FINAL, None), ("ITER 1", r2("crest_iter1"), 12.3),
                              ("IT2 A: LOUVRES", r2("crest_A"), 12.3), ("IT2 B: STAIRCASE", r2("crest_B"), 12.3),
                              ("IT2 B2: TIME RELIEF", r2("crest_B2"), 12.3),
                              ("IT2 C: LOUVRE+ECHO", r2("crest_C"), 12.3)],
                  [12.5, 12.75, 12.95, 13.15, 13.45]),
    "G4_shards": (19.3, 22.3, [("ORIGINAL = ITER 1", FINAL, None), ("IT2 A: CARDS", r2("shard_A"), 19.3),
                               ("IT2 B: PANES", r2("shard_B"), 19.3),
                               ("IT2 C: SHADOW FIRST", r2("shard_C"), 19.3)],
                  [19.6, 20.2, 20.8, 21.4, 22.1]),
    "G5_opening": (0.0, 1.2, [("ORIGINAL", FINAL, None), ("ITER 1", f"{R1}/M1_page_revised.mp4", 0.0),
                              ("IT2 FIX", r2("open_fix"), 0.0)],
                   [0.2, 0.3, 0.4, 0.6, 0.9]),
}

if __name__ == "__main__":
    want = sys.argv[4:] or list(AREAS)
    for name in want:
        t0, t1, cols, ts = AREAS[name]
        missing = [p for _, p, _ in cols if not os.path.exists(p) or os.path.getsize(p) < 10000]
        if missing:
            print("skip", name, "missing", missing); continue
        run7.grid(name, t0, t1, cols)
        run7.grid_frames(name, ts, t0)
