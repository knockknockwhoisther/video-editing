# ONE LINE — Phase 4: Sound design creative development

**Status:** proofs and comparison delivered. **Waiting for your direction choice.** No full mix and no mastering have been done. Nothing approved has been changed.

**Perception disclosure:** I cannot hear audio. Every critique, design and proof here was built and checked by code, measurement and craft reasoning. Your listening is the judgement that counts.

## Start here

1. Read `04_direction_comparison.md`, which ends with the recommendation.
2. Play `comparison/ONE_LINE_P4_REVIEW_2C_A_B_C_back_to_back_LOUDNESS_MATCHED_-23LUFS_1080x1920.mp4`. It runs 52 s: the current 2C mix, then A, B and C, each loudness-matched.
3. Then play each proof on its own, at its natural level: `direction_X/ONE_LINE_P4_DIRECTION_X_PROOF_1080x1920.mp4`.

## Deliverables

| Brief item | File |
|---|---|
| Phase 0 audit: measurements | `scripts/p0_audit.py` → `audit/p0_audit.json`, `audit/p0_mix_overview.png`, `audit/2c_fx_counts.json` (`scripts/count_2c_fx.py`) |
| Phase 1 critique | `01_existing_mix_critique.md` |
| Phase 2: three directions with sequence plans | `02_sonic_directions.md` → `direction_A/B/C/DIRECTION_*.md` |
| Reference research | `03_reference_research.md` |
| Phase 3: three audiovisual proofs | `direction_A/`, `direction_B/`, `direction_C/`. Each has a proof MP4, PREMASTER WAV, POSTMASTER WAV, a 25 s timeline-aligned PREMASTER WAV, a json report (every placement) and a spectrogram. |
| Phase 4 comparison and recommendation | `04_direction_comparison.md`, `comparison/` |
| Sources, generation log, costs, licensing | `sources/SOURCES_AND_LICENSING.md`, `sources/elevenlabs/` (10 MP3s, about 66.6 credits) |

## Proof format

The proofs are 12.0 s, built from the **approved baseline picture** (read only):

| Proof time | Reel time | Content |
|---|---|---|
| 0.00–4.00 | 3.40–7.40 | Opening tail, DROP, THE FOLD |
| 4.00–4.40 | — | Black slug, labelled with the next in-point |
| 4.40–6.80 | 12.00–14.40 | Corridor tail, TIME RELIEF, whip, THROTTLE head |
| 6.80–7.20 | — | Black slug |
| 7.20–12.00 | 19.10–23.90 | S7 THE CUT, LOCK, slate |

Sound is designed on the 25.000 s reel timeline and excerpted. Tails may ring up to 0.38 s into a slug.

## Technical notes

| | |
|---|---|
| Format | 48 kHz stereo, 32-bit float WAV. The MP4 audio is AAC 320k from the post-master. |
| Pre-master | The sum of buses. One identical trim on all buses sets the peak to −3.0 dBFS. No bus or stem is normalised on its own. |
| Post-master | The proof chain only, not a final master: 20 Hz high-pass (2nd order), then a 4× oversampled look-ahead peak limiter (ceiling −1.0 dBTP, 2 ms look-ahead, 120 ms release). No compression, no EQ, **no loudness target**. The limiter did no gain reduction in any proof. |
| Natural loudness | A −19.5, B −23.9, C −19.4 LUFS. The 2C reference cut is −13.8 LUFS (mastered). |
| Clicks | An automated detector found 0 in all three post-masters. |
| Reproduce | `python3 scripts/direction_A.py` (and `_B`, `_C`), then `python3 scripts/make_comparison.py` |

## Integrity (verified at the end of Phase 4)

| File | MD5 |
|---|---|
| Approved baseline picture | `06c4e8b48cb26097eccdf00c6c0f3d1f` (unchanged) |
| 2C mix | `09690bf22e20ba4ddb2fa77c1eeadfbf` (unchanged) |
| Original final film | `8ccdd697145049f8d99342fd798afcab` (unchanged) |
| 2C stems | Unchanged (git clean) |

Every output is inside `phase4/`.
