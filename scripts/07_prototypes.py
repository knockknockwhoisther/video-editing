"""Render the six stage-4 prototypes (540x960, 30 fps, with the soundtrack) into prototypes/.
Each prototype is a window of the real timeline, cut from the same frame function as the final.
Usage: python3 scripts/07_prototypes.py [id ...]   (ids 1-6; default all)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sb import film, render
from sb.core import ROOT

WAV = os.path.join(ROOT, "previews", "soundtrack_v1.wav")
PROTOS = {  # id: (file name, reel t0, reel t1)
    1: ("P1_typography_full_throttle", 1.000, 3.663),
    2: ("P2_layered_compositing_precision", 8.547, 13.431),
    3: ("P3_graphic_transitions_shards", 4.884, 8.547),
    4: ("P4_mono_and_colour_tension", 0.000, 2.442),
    5: ("P5_speed_and_motion_blur_climax", 13.431, 18.315),
    6: ("P6_logo_reveal_ending", 19.536, 25.000),
}

if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] or sorted(PROTOS)
    os.makedirs(os.path.join(ROOT, "prototypes"), exist_ok=True)
    for i in ids:
        name, t0, t1 = PROTOS[i]
        out = os.path.join(ROOT, "prototypes", name + ".mp4")
        render.render(film.frame, t0, t1, 0.5, out, wav_path=WAV, crf=18, preset="medium")
