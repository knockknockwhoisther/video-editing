"""Stage 4 runner.
python3 film/run4.py stills 0.5,4.9,7.0 [--scale 0.5] [--out name]
python3 film/run4.py sound
python3 film/run4.py preview S1 [S2 ...] [--scale 0.5]"""
import os, sys, time
args = sys.argv[1:]
scale = args[args.index("--scale") + 1] if "--scale" in args else "0.5"
os.environ["CX_SCALE"] = scale
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "_lib")); sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import ol, cx  # noqa: E402
import tl  # noqa: E402

OUT = os.path.join(ROOT, "stage4")
WAV = os.path.join(OUT, "one_line_stage4_mix.wav")


def film_frame(t, ctx=None):
    if t < tl.PORTAL:
        import paper
        return paper.frame(t)
    if t < tl.SEAM_45:
        import corridor_frame
        return corridor_frame.frame(t)
    if t < tl.SEAM_67:
        import typeworld
        return typeworld.frame(t)
    import mark
    return mark.frame(t)


if __name__ == "__main__":
    cmd = args[0]
    if cmd == "stills":
        ts = [float(x) for x in args[1].split(",")]
        name = args[args.index("--out") + 1] if "--out" in args else "stills"
        print(cx.stills(film_frame, ts, os.path.join(OUT, "stills", f"{name}.jpg"), cols=6))
    elif cmd == "sound":
        import sound
        print(sound.build(WAV))
    elif cmd == "preview":
        from sb.render import render as sb_render
        for sid in [a for a in args[1:] if a.startswith("S")]:
            sq = [s for s in tl.SEQS if s[0] == sid][0]
            out = os.path.join(OUT, "previews", f"{sq[0]}_{sq[1].lower().replace(' ', '_')}.mp4")
            t0 = time.time()
            sb_render(lambda t, ctx: np.clip(film_frame(t, ctx), 0, 1), sq[2], sq[3], cx.S, out, wav_path=WAV,
                      crf=18, grain_amt=0.02)
            print(sid, "preview", round(time.time() - t0, 1), "s", flush=True)
