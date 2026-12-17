# ONE LINE: Phase 3 baseline, review package for Phase 4 (sound)

**Prepared:** 2026-12-17, from repository `main` at the Phase 3 closure (baseline commit `d8c0390`).

**How it was made:**
- Every file is a byte-identical copy of the project file at the same relative path. Checksums are in `CHECKSUMS.md5`.
- Nothing in the project was modified, re-rendered or regenerated.
- Only this README and `CHECKSUMS.md5` are new.

**What I could not check:** I cannot listen to audio or watch video. The audio figures below are measurements, not listening judgements.

## 1. Essential files
| Requested | File in this package | Status |
|---|---|---|
| Complete final film | `one_line/stage7/iteration_03/phase3_camera/renders/ONE_LINE_P3_CAMERA_BASELINE_APPROVED_1080x1920.mp4` | included. MD5 `06c4e8b48cb26097eccdf00c6c0f3d1f`, 79,318,800 bytes |
| The exact 2C mix used in the film (WAV) | `one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix.wav` | included. MD5 `09690bf22e20ba4ddb2fa77c1eeadfbf`. This is the WAV that was AAC-encoded into the film: zero lag, correlation 0.99925 with the film's audio, residual −28 dB (the AAC encode) |
| Stem: original dialogue / source audio | — | **unavailable.** The film has no dialogue. The footage's own audio was used only as "engine beds" inside the mix and was never exported as a stem. Its source file is included (section 4) |
| Stem: music | — | **unavailable as a stem.** The music bus was never written separately. The source song is included (section 4) |
| Stem: sound effects | — | **unavailable.** The effects (impacts, whooshes, paper fold, cuts, ticks, pings, the "pen" line tone) are synthesised in code and summed directly into the mix |
| Stem: ambience / room tone | — | **unavailable.** The S8 paper room tone is synthesised on the effects bus. There is no separate ambience recording or stem |
| Additional audio layers | — | **unavailable.** The mix has exactly three internal buses (music, fx, eng), and none was written to disk |

**Why there are no stems:** `film7/sound7.py` renders the three buses in memory, sums them, normalises the result to −14 LUFS, applies the true-peak limiter and writes only the stereo mix. Stems could be produced from the same script, but that would be a new render. Per your instructions I have not done it.

## 2. Project and creative documentation
| Requested | File | Status |
|---|---|---|
| `manifest_p3.md` | `one_line/stage7/iteration_03/phase3_camera/manifest_p3.md` | included |
| `evaluation.md` | `one_line/stage7/iteration_03/phase3_camera/evaluation.md` | included |
| `audit/camera_audit.md` | `one_line/stage7/iteration_03/phase3_camera/audit/camera_audit.md` | included |
| `BASELINE.md` | `one_line/stage7/iteration_03/phase3_camera/BASELINE.md` | included |
| (closure QC, for context) | `one_line/stage7/iteration_03/phase3_camera/qc/INTERP_QC_REPORT.md` | included |
| Sound-design notes, cue sheet, timing map | `one_line/stage7/iteration_02c_precision/sound/sound_design_plan.md` | included: the full timing map in reel seconds, layer list, levels, clocks, and requirements for a human sound designer |
| Machine-readable cue list | `one_line/stage7/iteration_02c_precision/sound/one_line_2c_mix_events.json` | included: 48 designed events (time, label), written by `sound7.py` |
| Objective sound checks | `one_line/stage7/iteration_02c_precision/sound/sound_checks.md` | included: loudness, true peak, silence check, onset alignment per event |
| Documentation of the 2C mix and its construction | `sound_design_plan.md` (above), `one_line/stage7/iteration_02c_precision/evaluation.md` (2C iteration evaluation, including the sound) and `one_line/stage5/ONE_LINE_stage5_6_report.md` (Stage 5, where the procedural mix approach was first built) | included |

## 3. Visual comparisons
| Requested | File | Status |
|---|---|---|
| Full-length comparison | `one_line/stage7/iteration_03/phase3_camera/renders/COMPARE_P2_vs_P3_full.mp4` | included (with audio) |
| Five sequence comparisons | `one_line/stage7/iteration_03/phase3_camera/renders/sequences/SEQ_01…SEQ_05_*_P2_vs_P3_full_then_half_speed.mp4` | included. **Picture only, no audio track** (made that way, because each runs at full then half speed). The S6/S7 hero sequence is `SEQ_05_s6_s7_hero_…` |

## 4. Audio technical information
Measured on the files in this package with ffmpeg `ebur128` (true peak, 4× oversampled):

| | Format | Integrated | LRA | True peak | Duration |
|---|---|---|---|---|---|
| `one_line_2c_mix.wav` | PCM 16-bit, 48 kHz, stereo | **−13.9 LUFS** | 5.1 LU | **−1.9 dBTP** | 25.000 s |
| Audio track of the baseline film | AAC-LC, 48 kHz, stereo, ~324 kb/s | **−14.0 LUFS** | 5.1 LU | **−1.5 dBTP** | 25.000 s |

The film's true peak is 0.4 dB higher than the WAV's because the lossy AAC encode overshoots. The mix's own limiter ceiling is −2 dBTP. A Phase 4 delivery should set the ceiling with the AAC encode taken into account.

### Source files and generated audio
| Layer | Source | In package | Provenance / licence |
|---|---|---|---|
| Music | `source/audio/gangsta_gangsta.mp3`, MP3, 336.98 s. The film uses song time 6.862–31.862 s (reel 0 = song 6.862 s; the drop at song 11.746 s = reel 4.884). Music is cut hard at LOCK (21.978) with a 12 ms fade, and ducked under a 650 Hz low-pass from 12.62 to 13.15 | included, MD5 `373dccbb288818942c1b18c6b52961df` | **You supplied this file.** Its container metadata (major brand `dash`, encoder Lavf58.29.100) suggests it was extracted from a streamed source. **Artist, rights holder and licence are unknown and unavailable.** Clear the licence before any public use |
| Engine beds | the audio track of `source/footage/superbike_footage_640x268.mp4` (the original source footage; the mix reads its audio from this file, not from the 1080p upload) | included, MD5 `09d541a8b92b18570b34cff07f1be364` | **You supplied this file. Licence unknown and unavailable** |
| Sound effects, pen tone, room tone | synthesised (filtered noise, sines, envelopes) by `film7/sound7.py` with helpers in `scripts/sb/audio.py` and `concepts/_lib/cx.py` | the code is included; no audio files exist | generated in this project; no third-party samples are used |

### Scripts used to assemble the 2C mix
| File | Role |
|---|---|
| `one_line/film7/sound7.py` | the 2C mix: every event and its level and pan, the TIME RELIEF clock mapping, the music low-pass, the pen-tone drive. Run as `python3 film7/sound7.py OUT.wav` |
| `one_line/film7/sound.py` | the earlier (Stage 5/2B) mix script that `sound7.py` superseded; for reference |
| `one_line/film7/tl.py` | the timeline constants (song offset `M0`, sequence seams, LOCK) |
| `concepts/_lib/cx.py` | the `Sound` class: the music window, the fx and eng buses, loudness normalisation to −14 LUFS, the −2 dBTP true-peak limiter |
| `scripts/sb/audio.py` | decoding of the music and footage audio (48 kHz), fades, panning, synthesis helpers |

`sound7.py` takes its event times from the picture code (camera and animation modules in `one_line/film7/` and `one_line/_lib/`). It runs only inside the full repository, not from this package alone.

| Requested | Status |
|---|---|
| DAW / audio project files (Pro Tools, Reaper, Logic, etc.) | **unavailable.** None exists; the mix was built entirely in code |
| Recorded SFX or foley source files | **unavailable.** None exists; every effect is synthesised |
| Asset licences / clearance documents | **unavailable.** None exists for the music or the footage |

### Also present in the project but not included
`one_line/stage7/iteration_02c_precision/sound/test_mix.wav` (with `test_mix_events.json`): an earlier 2C test render, **not** the mix used in the film. Its MD5 `098d98d81e2b911c69750959742ea232` differs from that of `one_line_2c_mix.wav`.
