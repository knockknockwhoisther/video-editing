# ONE LINE: 2C mix stems (exported for the Phase 4 review)

These are the four layers of `one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix.wav`, the exact mix in the approved Phase 3 baseline film. They were exported on request. Nothing existing was modified: the original mix, the film and the review package are unchanged.

I cannot listen to audio. Everything below is measured.

| File | Contents | Active | Integrated | True peak |
|---|---|---|---|---|
| `ONE_LINE_2C_STEM_1_MUSIC.wav` | the song window (song 6.862–31.862 s) with its 2C treatment: the 0.3 s hole before the portal, the 650 Hz low-pass during TIME RELIEF (12.62–13.15), the hard cut at LOCK 21.978 | 0.00–21.99 s | −15.0 LUFS | −3.1 dBTP |
| `ONE_LINE_2C_STEM_2_FX.wav` | every synthesised effect: impacts, whooshes, paper fold, ticks, pings, the six cuts, the release, the separations, the ink fills, the continuous "pen" line tone. Excludes the room tone | 0.05–24.83 s | −18.2 LUFS | **+1.8 dBTP** |
| `ONE_LINE_2C_STEM_3_ENGINE.wav` | engine beds from the source footage's own audio | 0.61–19.05 s | −28.8 LUFS | −13.8 dBTP |
| `ONE_LINE_2C_STEM_4_ROOMTONE.wav` | the faint synthesised paper room tone under the S8 hold (on the FX bus in the mix, split out here) | 22.03–25.00 s | −38.0 LUFS | −26.8 dBTP |

## Format
- WAV, IEEE 32-bit float, 48 kHz, stereo, exactly 25.000 s; all four stems start at reel 0.
- **Levels are exactly as they sit in the mix**: each bus is at the final gain the mix's loudness loop chose (music −1.8 dB, fx and engine −0.8 dB), with the mix's 10 ms end fade.
- **The stems are before the master chain.** In the mix, the sum goes through a look-ahead peak limiter and then a −2 dBTP true-peak limiter. The stems are not limited, so:
  - the FX stem peaks above 0 dBFS (true peak +1.8 dBTP; it is stored in float, so nothing is clipped);
  - the raw sum of the four peaks at +2.68 dBFS;
  - do not convert the stems to fixed-point without lowering the gain first.

## Verification (`stem_verification.json`)
| Check | Result |
|---|---|
| Re-running the unchanged 2C builder reproduces the original mix | **bit-identical**: 0 LSB difference (`_regenerated_2c_mix_check.wav`) |
| The four stems summed and passed through the mix's own master chain, compared with the original mix (16-bit) | max 1 LSB; 99.9995% of samples identical |
| The four stems summed raw (no limiters), compared with the mix | residual −20.4 dB. The limiters reduce the gain by more than 0.5 dB in 3.8% of 10 ms windows. The strongest reduction is on the four big hits: DROP 4.88 (−3.0 dB), PORTAL 9.77 (−4.8 dB), RELEASE 20.60 (−4.7 dB) and LOCK 21.98 (−2.4 dB) |

## How they were made
`../scripts/export_2c_stems.py`:
- runs the unchanged `film7/sound7.py` builder with the Phase 3 camera switch off (`S7V=p3=0`), so the event times come from the 2C picture clock the mix was timed to;
- writes into this folder only;
- keeps each bus at its final gain and records the room-tone call separately.

`../scripts/verify_2c_stems.py` produced the checks above.

## Not included
- **Dialogue:** there is none.
- **Individual effect elements:** not split further. Each sound is generated per event in code, not stored as a file.
- **Licences:** music and footage licences remain unavailable (see the review package README).
