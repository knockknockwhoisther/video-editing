"""Statistical sampler: what is the main thread doing while a frame renders (cProfile misses it)."""
import os, sys, time, threading, collections, traceback
fl = [int(x) for x in sys.argv[1].split(",")]
sys.argv = ["run7", "--scale", "1.0", "--iter", "scratch"]
sys.path.insert(0, "/home/user/superbike_project/one_line/film7")
import run7
run7.film_frame(fl[0] / 30)
main = threading.main_thread().ident
cnt = collections.Counter(); on = [True]
def samp():
    while on[0]:
        fr = sys._current_frames().get(main)
        if fr:
            st = traceback.extract_stack(fr)[-6:]
            cnt[" < ".join(f"{os.path.basename(s.filename)}:{s.lineno}:{s.name}" for s in reversed(st))] += 1
        time.sleep(0.05)
th = threading.Thread(target=samp, daemon=True); th.start()
for f in fl:
    t = time.time(); run7.film_frame(f / 30); print(f, round(time.time() - t, 1), "s")
on[0] = False
tot = sum(cnt.values())
for k, v in cnt.most_common(15): print(f"{100*v/tot:5.1f}%  {k}")
