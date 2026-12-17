"""Regenerate an experiment's soundtrack (with the true-peak limiter) and swap it into the rendered mp4,
copying the video stream untouched. Usage: python3 remux_audio.py concept_01 [concept_02 ...]"""
import os, sys, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cx

for cdir in sys.argv[1:]:
    d = os.path.join(ROOT, cdir)
    spec = importlib.util.spec_from_file_location(f"b_{cdir}", os.path.join(d, "build.py"))
    mod = importlib.util.module_from_spec(spec); sys.argv_saved = sys.argv; spec.loader.exec_module(mod)
    for name, (fn, dur, snd, out) in mod.EXPS.items():
        mp4 = os.path.join(d, f"{out}.mp4")
        if not os.path.exists(mp4):
            continue
        wav = os.path.join(d, "graphics", f"{out}.wav")
        snd(wav)
        tmp = mp4 + ".tmp.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", f"{dur:.4f}", tmp], check=True)
        os.replace(tmp, mp4)
        i, tp = cx.lufs(mp4)
        print(f"{out}: {i:.1f} LUFS, true peak {tp:.1f} dBTP (as encoded)")
