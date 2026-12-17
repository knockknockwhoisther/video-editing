# Concept 01 — THE LINE

**Idea.** Racing is reduced to one geometric act: the line a bike draws. One measured line runs through the
whole film. Kerbs, track edges, white lines and rails in the footage are found by line detection and rotated
onto the same page line, so every cut is a graphic match. The film moves from photograph to diagram to logo,
and the line finally becomes the 62.2° slant of the logo's shards.

**Look.** Swiss editorial / technical drawing. Warm paper (#EEECE6), ink (#141414) and one red (#E1063C)
that is only ever the line. Inter (variable weights) for headlines, IBM Plex Mono for measurements. Photos
sit on paper as rotated, cropped plates.

## Experiments (540×960 preview scale, 30 fps, −14 LUFS)
| file | what it tests |
|---|---|
| `C01_E1_continuation.mp4` (5.6 s) | Graphic match cuts along one page line. Five shots are stabilised and rotated so the measured kerb or edge sits exactly on the line. ONE / LINE are set on the line and rise out of it, with ink/paper knockout over photos. Mono labels give the source timecode and the measured angle. |
| `C01_E2_measure.mp4` (4.6 s) | Measuring the lean. CSRT tracking of helmet and tyre on #6 gives a live lean axis. A protractor arc, a dashed vertical and a large numeric readout follow it. Re-crops land on beats, and "LEAN" is set along the axis. |
| `C01_E3_line_to_logo.mp4` (4.6 s) | The kerb photo squashes into the line. The line rotates to the logo's slant, a pen traces shards A–D and they fill. The wordmark wipes in on the music cut. |

## Files
- `build.py` — all three experiments (`python3 build.py [e1 e2 e3] [--stills]`).
- `graphics/` — stabilisation and track caches (json), stills check sheets, soundtracks (wav).
- Shared toolkit: `../_lib/cx.py`.
