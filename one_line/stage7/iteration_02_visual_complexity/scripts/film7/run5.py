"""Stage 5 runner: the whole film on one 750-frame grid.
python3 film/run5.py sound                         -> stage5/one_line_mix.wav
python3 film/run5.py film 0.5 stage5/review/x.mp4  -> review render (parallel lossless chunks, one encode)
python3 film/run5.py film 1.0 final/one_line_superbike_final.mp4
python3 film/run5.py stills t1,t2,... --out name [--scale 1.0]
python3 film/run5.py chunk f0 f1 scale out.mkv     (internal)"""
import os, sys, time, subprocess
args = sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJ = os.path.dirname(ROOT)
scale = "0.5"
if args and args[0] == "chunk":
    scale = args[3]
elif args and args[0] == "film":
    scale = args[1]
elif "--scale" in args:
    scale = args[args.index("--scale") + 1]
os.environ["CX_SCALE"] = scale
sys.path.insert(0, os.path.join(ROOT, "_lib")); sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PROJ, "scripts"))
import numpy as np  # noqa: E402
import ol, cx  # noqa: E402
import tl  # noqa: E402
from run4 import film_frame  # noqa: E402

OUT = os.path.join(ROOT, "stage5")
WAV = os.path.join(OUT, "one_line_mix.wav")
FPS = 30
NF = int(round(tl.DUR * FPS))          # 750
GRAIN = 0.02


def chunk(f0, f1, sc, out):
    from sb.core import grain, W, H
    w, h = int(W * sc), int(H * sc)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264rgb", "-preset", "ultrafast", "-crf", "0", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    st = time.time()
    for f in range(f0, f1):
        img = np.clip(film_frame(f / FPS), 0, 1)
        img = grain(img, GRAIN, seed=f, scale=sc)
        p.stdin.write((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print(f"chunk {f0}-{f1} {time.time() - st:.0f}s", flush=True)


def film(sc, out, workers=4, size=50):
    tmp = os.path.join(OUT, "chunks", f"s{sc}")
    os.makedirs(tmp, exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    jobs = [(f0, min(NF, f0 + size)) for f0 in range(0, NF, size)]
    # the heavy middle first, so the pool ends evenly
    order = sorted(jobs, key=lambda j: -(1.0 if 140 <= j[0] < 570 else 0.3))
    files = {j: os.path.join(tmp, f"c{j[0]:04d}.mkv") for j in jobs}
    running, st = [], time.time()
    queue = [j for j in order if not os.path.exists(files[j])]
    while queue or running:
        while queue and len(running) < workers:
            j = queue.pop(0)
            log = open(files[j] + ".log", "w")
            running.append((j, subprocess.Popen([sys.executable, __file__, "chunk", str(j[0]), str(j[1]), sc, files[j] + ".part.mkv"],
                                                stdout=log, stderr=subprocess.STDOUT)))
        time.sleep(2)
        for r in list(running):
            if r[1].poll() is not None:
                running.remove(r)
                if r[1].returncode != 0:
                    raise SystemExit(f"chunk {r[0]} failed, see {files[r[0]]}.log")
                os.replace(files[r[0]] + ".part.mkv", files[r[0]])
                print(f"done {r[0]}  ({len(queue)} queued, {len(running)} running, {time.time() - st:.0f}s)", flush=True)
    lst = os.path.join(tmp, "list.txt")
    with open(lst, "w") as fh:
        for j in jobs:
            fh.write(f"file '{files[j]}'\n")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", WAV,
           "-map", "0:v:0", "-map", "1:a:0",
           "-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-crf", "16", "-maxrate", "20M", "-bufsize", "40M",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
           "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{tl.DUR:.3f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    print("film", out, f"{time.time() - st:.0f}s", flush=True)


if __name__ == "__main__":
    cmd = args[0]
    if cmd == "chunk":
        chunk(int(args[1]), int(args[2]), float(args[3]), args[4])
    elif cmd == "film":
        film(args[1], args[2])
    elif cmd == "sound":
        import sound
        os.makedirs(OUT, exist_ok=True)
        print(sound.build(WAV))
    elif cmd == "stills":
        ts = [float(x) for x in args[1].split(",")]
        name = args[args.index("--out") + 1] if "--out" in args else "stills"
        os.makedirs(os.path.join(OUT, "stills"), exist_ok=True)
        print(cx.stills(film_frame, ts, os.path.join(OUT, "stills", f"{name}.jpg"), cols=6))
