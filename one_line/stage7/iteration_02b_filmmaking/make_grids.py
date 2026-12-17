"""Iteration 2B comparison grids against Iteration 2 (and the original), plus frame sheets.
python3 stage7/iteration_02b_filmmaking/make_grids.py [area ...]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.argv = [sys.argv[0], "noop", "--iter", "iteration_02b_filmmaking"] + sys.argv[1:]
sys.path.insert(0, os.path.join(ROOT, "film7"))
import run7  # noqa: E402

R2 = os.path.join(ROOT, "stage7", "iteration_02_visual_complexity", "renders")
RB = os.path.join(HERE, "renders")
FINAL = run7.FINAL


def r2(n):
    return os.path.join(R2, f"{n}.mp4")


def rb(n):
    return os.path.join(RB, f"{n}.mp4")


AREAS = {
    "G1_fold": (4.9, 9.8, [("ORIGINAL", FINAL, None), ("IT2 SELECTED", r2("SELECTED_4.9-13.6"), 4.9),
                           ("IT2B", rb("SELECTED_2B_4.9-13.8"), 4.9)],
                [5.3, 5.9, 6.3, 6.7, 7.1, 7.7, 8.4, 9.2]),
    "G2_corridor_crest": (9.8, 13.6, [("ORIGINAL", FINAL, None), ("IT2 SELECTED", r2("SELECTED_4.9-13.6"), 4.9),
                                      ("IT2B", rb("SELECTED_2B_4.9-13.8"), 4.9)],
                          [10.4, 11.2, 12.0, 12.6, 12.85, 13.05, 13.25, 13.5]),
    "G3_S7": (19.3, 22.3, [("ORIGINAL", FINAL, None), ("IT2 C: SHADOW FIRST", r2("shard_C"), 19.3),
                           ("2B DRAW: ONE STROKE", rb("s7proto_DRAW"), 18.9), ("2B RAISE: THE LIFT", rb("s7proto_RAISE"), 18.9),
                           ("2B CUT: THE BLADE (SEL.)", rb("s7_CUT"), 18.4)],
              [19.5, 19.9, 20.4, 20.7, 21.0, 21.4, 21.8, 22.2]),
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
