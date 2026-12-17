import os, sys, cProfile, pstats
fl = [int(x) for x in sys.argv[1].split(",")]
sys.argv = ["run7", "--scale", "1.0", "--iter", "scratch"]
sys.path.insert(0, "/home/user/superbike_project/one_line/film7")
import run7, time
run7.film_frame(fl[0] / 30)      # warm caches
pr = cProfile.Profile()
for f in fl:
    t = time.time(); pr.enable(); run7.film_frame(f / 30); pr.disable(); print(f, round(time.time() - t, 2), "s")
st = pstats.Stats(pr); st.sort_stats("cumulative").print_stats(28)
