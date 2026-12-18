# ज़िंदगी / ZINDAGI: a choreography for machines, water & air

An independent creative stress test built from two supplied assets: *Redbull f1 takes Miami - Johnny FPV.mp4* and *Zindagi Meri Dance Dance*. It is 43.4 s at 3840×2160, 23.976 fps.

**Watch:** `renders/ZINDAGI_preview_1080p_compatible.mp4` (most compatible: H.264 Main 4.0, plays on phones and in-app viewers), `renders/ZINDAGI_4K_delivery.mp4` (4K) or `renders/ZINDAGI_1080p_delivery.mp4`. Contact sheet: `renders/ZINDAGI_contact_sheet.jpg`.
The ProRes 422 HQ master (3.96 GB) is too large for git. Regenerate it with the pipeline below (it lands in `renders/master/`).

## Documents
| Doc | |
|---|---|
| `BRIEF.md` | The brief, verbatim |
| `docs/01_shot_inventory.md` | Every shot, natural transitions, visual rhymes |
| `docs/02_music_analysis.md` | Whole-song analysis, chosen section, film clock |
| `docs/03_creative_direction.md` | Thesis, colour, type, graphics, transitions, sound philosophy |
| `docs/04_timeline_map.md` | Frame-accurate timeline as built |
| `docs/05_prototypes.md` | Five prototypes: what was kept, fixed or rejected |
| `docs/06_qa_report.md` + `qa_report.json` | Technical QA |
| `docs/07_render_performance.md` | Render times, memory |
| `docs/08_evaluation.md` | Honest scores |

## Pipeline (reproducible)
```
cd scripts
python3 01_footage_analysis.py      # needs proxy/proxy_540_allintra.mp4 (ffmpeg command in docs/07)
python3 02_contact_sheets.py; python3 03_music_analysis.py; python3 04_music_map.py; python3 05_music_zoom.py
# source frame cache: ffmpeg -i <source> -q:v 2 -start_number 0 cache/src4k/f%05d.jpg  (and a 1920x1080 copy in cache/src1k)
python3 06_grade_test.py
python3 07b_freeze_masks.py         # roto masks for the count-in freezes (07 = rejected inpaint version)
python3 12_track.py; python3 13_planar_track.py; python3 14_skyline.py; python3 15_ground_planes.py
ZSCALE=0.5 python3 10_prototype.py NAME FIRST LAST    # any range as a 1080p prototype with the song
python3 20_sound.py; python3 21_audio_map.py          # sound design + mix + loudness master
ZSCALE=1.0 python3 30_render_final.py                 # 4K frames (resumable)
ZSCALE=1.0 python3 31_encode.py                       # master + deliveries
ZSCALE=1.0 python3 40_qa.py; ZSCALE=1.0 python3 41_contact_sheet.py
```
Film code: `zcore.py` (grade, re-timing, notation, type, writer), `film_a.py` (opening, stabs, count-in), `film_b.py` (release, phrase 1), `film_c.py` (phrases 2–7 and end card; `film_c_v1.py` keeps the v1 with the rejected displacement morph), `film.py` (dispatcher).

Analysis outputs: `analysis/` (frame metrics, shots, tracks, homographies, music maps, checks).
Prototypes: `prototypes/` (P1–P5 and the full 1080p v1 proof).
