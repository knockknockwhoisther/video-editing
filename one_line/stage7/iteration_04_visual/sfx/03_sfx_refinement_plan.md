# ONE LINE — Iteration 4 · 03 · Sound-effects refinement plan (FX, engine and room-tone stems only)

**Scope.** The 2C music and sonic identity are approved and are not touched. This plan does not change:

- the song, its edit or its timing;
- the music stem (`STEM_1_MUSIC`, MD5 `53ea9b26…`);
- the musical structure: the low-pass at TIME RELIEF and the music cut before the LOCK stay as they are.

Only these three stems are in play:

- `STEM_2_FX` (`21f99c6e…`);
- `STEM_3_ENGINE` (`408ff0aa…`);
- `STEM_4_ROOMTONE` (`38a3d806…`).

All three are in `phase4_prep/stems_2c/`.

**Method disclosure.** I cannot hear. Every finding comes from one of three sources:

- the builder code (`film7/sound7.py`);
- the instrumented placement count (`phase4/audit/2c_fx_counts.json`: 204 FX placements);
- the Phase 4 measurements (`phase4/audit/p0_audit.json`).

Perceptual statements are inferences. Your listening decides.

**Reversibility.** The refined FX, engine and room tones would be built as **new stems** in `iteration_04_visual/sfx/`. They are summed with the **untouched** music stem through the same master chain as 2C, then loudness-matched for A/B against the 2C mix. Nothing overwrites `one_line_2c_mix.wav` or the 2C stems. Every change is a named, individually switchable item in the builder, so any single one can be reverted.

---

## 1. Audit of the three stems

| Finding | Evidence | Verdict |
|---|---|---|
| **Whooshes everywhere.** There are 41 procedural whooshes (filtered noise with a pan sweep), placed on almost every camera move. | Instrumented count. | **Generic and synthetic.** The most "template" element in the film. Most carry no information the picture doesn't already give. |
| **The same anticipation four times.** A riser plus reverse impact before DROP, PORTAL, S7 and LOCK, and a short reverse "blade drop" before each S7 cut (4 risers and 8 reverse impacts). | Count and event list. | **Predictable.** Each one makes the next one obvious. |
| **Sub impacts on top of a bass-heavy song.** There are 8. | From DROP on, 37–78% of energy is below 60 Hz. The limiter takes −3.0 dB at DROP, −4.8 at PORTAL, −4.7 at RELEASE and −2.4 at LOCK. | **Too loud, and redundant.** The FX stem's sub stacking is a direct cause of the limiter pumping on the film's biggest moments. The FX stem's true peak is +1.8 dBTP before the master. |
| **Pings and ticks** (54 + 68). | Pings run 1319–2637 Hz, stepped in semitones at TIME RELIEF and S7. Ticks are short clicks. | **The right idea, but synthetic.** Sine pings and clicks read as UI sounds. They need material: metal, glass, a watch movement. |
| **Paper is shaped noise.** The fold, crackle and wall thump are synthesized. | Code. | **Lacks material character.** The paper world, the film's identity, doesn't *sound* like paper. |
| **TIME RELIEF is the busiest moment.** 21 events in 1.65 s (12.7/s) during the film's most suspended image. | Event list. | **Should be reduced.** This is the clearest place where subtraction helps. |
| **The engine is almost absent.** It is real footage audio, but sits at −28.8 LUFS and 0–3% of section energy after the opening. | Stem measurement. | **The one authentically MotoGP sound is buried.** A mix issue, not a source issue. |
| **The S7 cuts** each get a blade drop, crack and ping (15 events in 2.75 s). | Event list. | **The cuts should sound like one blade on one material.** Today they sound like three generic layers. |
| **The LOCK** gets a riser, reverse impact, crack, sub, 2.6 s ping, then room tone. | Event list. | **A generic sting** under a cut-to-silence that is otherwise right. |
| **Room tone** appears only after the lock. | Code. | **Correct.** Keep it. It could also be used *once* earlier, as the sound of stillness (see X5 below). |

## 2. Plan: what to remove, reduce, replace and add

Targets are measurable, so the result can be checked against the plan, not just against my opinion:

| Measure | 2C | Target |
|---|---|---|
| FX placements | 204 | about 85–100 |
| Whooshes | 41 | 10–12 |
| Sub impacts | 8 | 2 (DROP, RELEASE) |
| Limiter gain reduction at DROP, PORTAL, RELEASE, LOCK | −3.0 / −4.8 / −4.7 / −2.4 dB | at most −2 dB each |

Integrated loudness after re-mastering is matched to 2C, so the music is not perceived as quieter or louder.

| # | Event | Time (s) | 2C treatment | Refined treatment | Source |
|---|---|---|---|---|---|
| 1 | Page pick-up, fold, crease | 4.88–6.5 | Shaped-noise fold and crackle; whoosh; sub at the fold | **Real paper**: one fold, one crease transient on the 5.40 beat; dry and close. Remove the fold whoosh and the sub. | ElevenLabs `el01` paper fold (crease transient measured at 2.36 s in the file) |
| 2 | Cards standing up in the chase | 7.3–8.2 | A whoosh per card | **Card set-downs**: short, dry board-on-board ticks, panned to each card. No whooshes. | `el01` (transient slices), plus 2–3 new card foley generations (≈6 credits) |
| 3 | Portal into the visor | 9.4–9.77 | Riser, reverse impact, crack, sub | **One air movement**: a single filtered rush that closes as the hole closes, and a visor-latch click at the moment of entry. Remove the riser and the sub. | Shaped rush (kept, re-cut) plus `el05` steel latch (transient 1.15 s) |
| 4 | Corridor panels | 9.8–12.3 | Whooshes per panel | **Doppler pass-bys of the real engine**, 3 of them, timed to panels near the lens. Others stay silent. | Footage engine windows (e.g. 721–723 s, a pitched 420–520 Hz pass) |
| 5 | TIME RELIEF slats and staircase | 12.30–13.95 | 7 slat ticks, descending pings, 13 corner ratchets, catch-up whoosh: 21 events | **Subtraction to 6 events**: 3 slat ticks (watch movement), 1 ratchet run *as a single gesture*, 1 catch-up, and the engine slowed into separate firings under the low-passed music. | `el06` chronograph ticks; `el08` engine, varispeed |
| 6 | THROTTLE letters standing | 14.04–15.42 | 3 rung ticks, rising pings, 2 long whooshes, sub at 15.15 | **One material per letter**: 8 heavy-board landings on each letter's spring overshoot, getting closer and drier. Remove the long whooshes and the sub. **Engine up to about −20 LUFS** under the track. | Card or board foley (new, ≈6 credits); `el08` full-throttle engine (f0 129 Hz) |
| 7 | Counter | 17.4–19.23 | Whoosh at 16.55; reverse impact into 17.40; sub at 17.62 (sound7.py lines 260–263) | **Into the O**: one close engine pass. **If X5 is approved**, then the hold: the FX drop to near-silence and the engine falls away to `el10` room tone for about 1.2 s. The music is unchanged, so this is quiet *in the FX only*. | `el08`, `el10` |
| 8 | S7: six cuts | 19.23–20.60 | Per cut: a reverse "blade drop", crack, ping and a short whoosh (lines 281–288) | **One blade, one material**: a scalpel on paper, unprocessed and close, per cut, with the existing semitone pitch idea moved into a *metal* resonance tuned to the same notes, much shorter. Remove the reverse blade drops. **If X2 is approved**, the first cut also gets a one-frame FX duck (a hard edge) before the first transient. | `el02` scalpel (transient 0.93 s), resonator tuned to 2C's note list |
| 9 | S7 release | 20.60–21.3 | Sub, piece whooshes ×4, ink pings ×4 | **Paper pieces falling**: 4 short, soft paper slides, receding (low-passed with distance), with a sub only on the release itself. **If X3 is approved**, the ink fills become one soft "ink" bloom (low-mid, no ping) rather than four pings. | `el01` slices; `el03` pen strokes |
| 10 | LOCK | 21.978 | Riser, reverse, crack, sub, 2.6 s ping, room tone | **A latch, then room**: the steel latch as the wordmark locks, a short tail, then `el10` room tone. Remove the riser, reverse impact and sub. The music cut stays exactly where it is. | `el05`, `el10` |

### Global treatments

- **Transient shaping.** Foley transients are kept sharp (no limiting on the FX bus). Body is controlled with a 6–10 ms attack window. The FX bus is high-passed at 45 Hz except at the two allowed sub moments, which removes the 2C FX stem's sub stacking.
- **Space per world.** A different short reverb per world, applied *only to the FX and engine*:
  - Editorial: dry, small room;
  - Spatial: a wide, early-reflection-only space;
  - Typographic: dark, short plate;
  - Brand: almost dry.
  
  This gives the four worlds different acoustics without touching the music.
- **Loud and quiet contrast.** Achieved by *removing* FX in TIME RELIEF and (if X5 is approved) the counter hold. Nothing is added to create it.
- **Panning.** Follows the picture: card side, panel side, and the blade's direction of travel. Nothing is panned that the picture doesn't motivate.

## 3. Licensing note on the sources

- The ElevenLabs generations (`phase4/sources/elevenlabs/el01–el10`) were made with the user's ElevenLabs account. See `phase4/sources/SOURCES_AND_LICENSING.md` for their terms.
- The footage engine audio has the same unknown licence status as the footage.
- No third-party sound library is proposed.

## 4. Process (when approved)

1. Build `sfx/build_fx_v4.py`. It re-uses `sound7.py`'s event times (so sync is identical) and replaces families according to the table above. Each row is a switch.
2. Render the new FX, engine and room stems. Sum them with the **original** `STEM_1_MUSIC` through the 2C master chain.
3. Verify:
   - music-stem MD5 unchanged;
   - the target counts and limiter gain reduction in the table above;
   - integrated loudness matched to 2C within 0.3 LU;
   - a spectrogram before and after.
4. Deliver:
   - 2C vs refined, loudness-matched, back to back;
   - per-row solo clips for the big moments (DROP, TIME RELIEF, S7, LOCK).
5. **You listen and choose row by row.** Rows you reject revert to 2C.

**Cost:** about 15 ElevenLabs credits for new card and board foley. Compute is negligible (minutes, not hours).

**Risk:**
- ElevenLabs generations vary. I would generate 2–3 takes per new sound and choose by measured transient and spectrum, but material realism can only be confirmed by your ears.
- If X1, X2, X3 or X5 is rejected, rows 7–9 lose their "if approved" parts. The rest of the plan is independent of the picture experiments.
