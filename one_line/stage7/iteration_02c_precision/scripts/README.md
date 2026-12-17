# Iteration 2C code snapshot

- `film7/`: the 2C film code (copied from `one_line/film7/` when 2C was delivered). New modules: `cut7.py` (S7 six cuts), `outro7.py` (ONE STROKE slate), `sound7.py` (re-timed mix). Changed: `crest7.py`, `typeworld.py` (TIME RELIEF STAIR/FRAME), `paper.py`, `page7.py` (THE FOLD), `mark.py`, `forge7.py`, `v7.py` (2C defaults).
- `render_frames.py`: the resumable frame renderer (survives container restarts).

  ```
  python3 stage7/render_frames.py frames film7 film2c_full 0 25 --scale 1.0 --worker J/N
  python3 stage7/render_frames.py encode film2c_full 0 25 --wav stage7/iteration_02c_precision/sound/one_line_2c_mix.wav
  ```
- The 2B comparison film is rendered from `one_line/film7_it2b/`, a frozen runnable copy of the 2B snapshot.
- Alternatives: `S7V="cutT=E|P|A"`, `S7V="relief=STAIR|FRAME|ARC"`, `S7V="outro=R|A|2B"`, `S7V="fold=2C|2B"`.
- The mix: `python3 film7/sound7.py OUT.wav` (needs run7's paths; see `iteration_02c_precision/cmp2c.py` and `sound_check.py` for comparisons and checks), `motion2c.py` for the motion analysis.
