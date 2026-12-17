# Direction A — "THE MACHINE IS THE SCORE"

> **Proof files (this folder)**
> - `ONE_LINE_P4_DIRECTION_A_PROOF_1080x1920.mp4`: the playable proof. 12.0 s, approved baseline picture, AAC 320k.
> - `ONE_LINE_P4_DIRECTION_A_PROOF_PREMASTER_f32.wav`: **pre-master**, 48 kHz / 32-bit float, peak −3.0 dBFS.
> - `ONE_LINE_P4_DIRECTION_A_PROOF_POSTMASTER_f32.wav`: **post-master** (proof chain below). This is the audio in the MP4.
> - `ONE_LINE_P4_DIRECTION_A_TIMELINE25s_PREMASTER_f32.wav`: the same sound on the 25.000 s reel timeline. Only the three proof windows are built; the rest is silence.
> - `report_DIRECTION_A.json`: every placed sound with its time, bus and gain; loudness; master statistics.
> - `proof_A_spectrogram.png`: diagnostic spectrogram and level curve.
>
> **Build:** `python3 scripts/direction_A.py` (uses `scripts/proof_lib.py`).
>
> **I have not listened to this.** Every description below says what was *built* and *measured*, not how it sounds.

## 1. Creative thesis

ONE LINE is a film about one machine drawing one line. In this direction the soundtrack contains nothing that isn't that machine. There is no song and no synthesiser.

- Every pitch comes from a real engine.
- Every rhythm is a combustion.
- Every silence is an ignition cut.

The film's musical structure is the bike's own: idle, throttle, the rev limiter, the quickshift, the ignition off, the exhaust cooling. The "music" is the engine played as an instrument. It is re-pitched to a C-centred pentatonic and sung through tuned resonators. That gives the film a recurring tonal identity without adding a single instrument.

Why it fits: the visual idea is *one line through four worlds*. Here the line is literally the engine's fundamental, which bends, steps, stops and resolves. MotoGP is the only brand that owns this sound.

## 2. Musical identity

| | |
|---|---|
| Style | Musique concrète / engine-derived minimalism. In lineage: Matthew Herbert's single-source records, and Nolan and Zimmer's practice of building a score's pulse from a recorded object (see references). |
| Instrumentation | Real engine audio only. Footage passes (113 s, 665 s, 721 s), plus one close generated engine (el08) and one idle-and-stop (el09). Exhaust-cooling ticks (el07) after the lock. |
| Tempo | The picture's 98.3 BPM grid. Pulse comes from engine events (cuts, pops, shifts) on that grid. There is no drum kit. |
| Harmony | C pentatonic. The engine is tuned to C3 (el08 measured 129.3 Hz, raised 20 cents). The rpm "melody" moves C → E → D (the fold), sits on G (corridor), and climbs G A C D E (S7). The tuned-comb "engine choir" sustains C / G / D. The lock is the only full C chord (C2 C3 G3 C4 E4). |
| Bass | The resonated C2 under DROP and the lock. There are **no sub impacts anywhere**. |
| Dynamics | Built from ignition: silence, full throttle, limiter stutter, off. Proof spread (5th–95th percentile of 400 ms RMS) is 20 dB. 2C was about 12 dB. |
| Transitions | Made by the engine's state changes: cut, shift, decelerate, accelerate. They are not FX. |
| Silence | Two designed silences: one beat before DROP (ignition cut), and 12.74–12.94 in TIME RELIEF (only the choir rings). |
| Existing song | **Replaced.** It is not used. |
| Licensing | No music licence is needed. The footage's audio has the footage's licence status (unknown). ElevenLabs output is covered by the subscription (see `sources/SOURCES_AND_LICENSING.md`). |

## 3. Sonic material palette

| Material | Source | Treatment |
|---|---|---|
| Distant engine | Footage 112.6 s (fundamental ≈107.5 Hz) | Retuned to C3, low-pass 1.6 kHz, mono, crescendo |
| Close full-throttle engine | el08, ElevenLabs | Real attack used at DROP. Steady 1.05–2.40 s held indefinitely by granular sustain at any pitch. |
| Engine choir | The engine itself | Tuned feedback-comb bank (C2 … D5) driven by the engine or by one combustion. Ring times are set per moment (0.9–3.2 s). |
| Combustion | 7 ms slices of el08 | Single firings, firing trains (196 → 9 per second), backfire pops |
| Idle / ignition off | el09 | THROTTLE head; the stop at LOCK |
| Cooling exhaust | el07 | After the lock, very low. One tick lands on the slate. |
| Room | el10 | Barely, after the lock |

## 4. Sequence-by-sequence treatment (full film)

Proof coverage is marked ▶. The other sections are the plan, and are not built.

| Section | Music | FX | Transition | Intensity | Space | Heard | Deliberately NOT heard |
|---|---|---|---|---|---|---|---|
| **0–4.88 Opening + DROP** ▶ (from 3.40) | Distant engine tuned to C. Choir C2+G2 as a near-subliminal drone. | none | **Ignition cut at 4.27: one beat of total silence.** DROP = the real throttle-opening attack. | 2/10 → 0 → 8 | Far and narrow → close and wide | The bike approaching under the page, then nothing, then the engine at full throttle | Riser, reverse-impact, whoosh, sub |
| **4.88–7.30 THE FOLD** ▶ | Engine rpm rises C→E as the page folds up. Choir C-C-G-D. | One combustion pop inside the shift | **The wall at 6.47 is a quickshift:** 45 ms ignition cut, pitch drops to D | 8 | Close, panning with the truck L→R | rpm climbing with the fold, the shift on the crease | Paper foley (the engine is the material here) |
| **7.30–9.77 Chase + PORTAL** | Engine at D/E, choir adds E | Pass-bys from the footage, used sparingly | PORTAL: engine ducks to idle for 0.3 s (2C's hole, made mechanical), then a downshift blip into the corridor | 7 → 3 → 8 | Wide, moving | Real pass-bys with doppler | Whooshes |
| **9.77–12.30 Corridor** | Engine sits on G at high rpm. Choir G-C. | none | — | 7, steady | Tunnel: a short metallic slap-back | One sustained note | Any event on every cut |
| **12.30–13.95 TIME RELIEF + whip** ▶ | The engine buzz decelerates into single firings. One firing per slat. **12.74–12.94: only the choir rings (G-C-D).** One firing per corner, then they accelerate back to full rpm (catch-up). The whip = the engine passing R→L with a doppler fall. | none | Time made audible: frequency becomes rhythm, then rhythm becomes frequency | 7 → 2 → 9 | Dry, close | Individual combustions | Low-pass on music (there is no music), whoosh, sub swell |
| **13.95–17.40 THROTTLE** ▶ (head only) | Starts at a close idle. Across the section the throttle opens *once*, progressively: idle → mid → full by 17.40. Pitch climbs C→G in one unbroken glide. | none | One continuous gesture matched to the section's even visual energy | 3 → 8, one ramp | Dry, black, anechoic | Throttle opening, nothing else | Rung ticks, pings, whooshes. **The section is not made busy.** |
| **17.40–19.23 Counter** | Engine held at G on the limiter. The choir thickens. | Limiter stutter at the 2 counter beats | Downshift blip into S7 | 8 | Close | Tension of a held rev | Sub impact (2C had −6 dB here) |
| **19.23–21.98 S7 THE CUT** ▶ | Engine on the limiter. **Each cut is a 70 ms ignition cut, and the pitch steps G-A-C-D-E.** SPINE: total cut, one deep combustion rings C-C-E. Pieces: four exhaust pops panned B D C A. Ink: four single firings ring C4 E4 G4 D5 (the last unresolved). | Pops only | The cut is literal: the sound is cut | 9 → 6 → 3 | Close, the pops spread across the stereo field | A rising line made of cuts | Blade, slice, crack, ping (all 2C) |
| **21.98–25.00 S8 LOCK** ▶ (to 23.90) | **The ignition is switched off on the lock.** One last firing rings the only full C chord of the film (C2 C3 G3 C4 E4, 3 s). | Exhaust cooling ticks, very low. One tick on the slate. Room. | Resolution as cadence, not as hit | 4 → 1 | Garage after the race | The engine stopping, a chord, cooling metal | Sting, sub, crack, ping |

## 5. What the proof contains (12.0 s)

| Proof time | Reel | Built |
|---|---|---|
| 0.00–0.87 | 3.40–4.27 | Distant footage engine, tuned to C, crescendo; choir drone |
| 0.87–1.48 | 4.27–4.88 | **Silence** (ignition cut) |
| 1.48 | 4.884 DROP | el08 real attack + sustained engine on C + choir C2 C3 G3 D4 |
| 2.00–3.07 | 5.40–6.47 | rpm glide C→E. 6.47: 45 ms cut + pop + pitch to D. |
| 4.00–4.40 | — | slug |
| 4.40–4.70 | 12.00–12.30 | Engine on G, choir |
| 4.70–4.95 | 12.30–12.55 | Firing train 196 → 9 per second |
| 4.95–5.14 | slats | 7 single firings, falling a semitone each |
| 5.14–5.34 | 12.74–12.94 | Choir only (G-C-D, 1.5 s ring) |
| 5.34–6.10 | corners → catch-up | One firing per corner, accelerating back into the engine |
| 6.10–6.35 | whip | Engine passes R→L, doppler fall |
| 6.35–6.80 | THROTTLE | Close idle (el09) |
| 7.20–8.70 | 19.10–20.60 | Limiter: 5 ignition cuts with pops, pitch G A C D E |
| 8.70 | SPINE | Total cut, deep combustion, C-C-E ring |
| 8.78–8.96 | pieces | 4 panned pops |
| 9.32–9.68 | ink | Firings ring C4 E4 G4 D5 |
| 9.91–10.08 | LOCK | el09 ignition-off + C chord rung once (3.2 s) |
| 10.6–12.0 | slate | Exhaust cooling (−36 dB), one tick at 23.03 |

**Measured (post-master proof):**
- integrated −19.5 LUFS; true peak −3.8 dBTP; 0 limiter gain reduction;
- 400 ms RMS spread 20 dB;
- section RMS: opening −33, DROP −19, fold −20, TIME RELIEF −26, cuts −20, lock −27 dBFS;
- the click detector found no clicks.

## 6. Method and processing (documented)

- **Granular sustain** (`proof_lib.granular_sustain`): 90 ms Hann grains at 50% overlap, read from random positions inside el08's steady region, each resampled by the pitch curve. Pitch and duration are independent, and no audible loop point is designed in.
- **Engine choir** (`comb_bank`): parallel feedback combs at the chord frequencies. A common T60 sets the ring time; output is low-passed at 1.8–5 kHz.
- **Firing trains** (`grain_train`): one 7 ms combustion slice retriggered on an exponential rate curve.
- **Levels:** each source clip is set to a known RMS before placement (a source-clip level match, not a bus or stem normalisation). The buses are summed. One identical trim (−0.88 dB) on all buses brings the pre-master peak to −3.0 dBFS.

## 7. Risks and open questions

- **Granular texture.** A held engine can sound synthetic, or "phasey", if the grain choice is too regular. Unverified, because I can't listen.
- **Tuning.** A pitched engine is close to the "engine-as-music" cliché seen in car advertising. The pentatonic choir must stay subliminal.
- **Monotony risk.** This is a single-material palette across 25 s. The full design needs the footage's pass-bys and real gear-change variety in the Chase and Counter sections.
- **Source quality.** The footage audio is 44.1 kHz AAC, and its licence is unknown. A production version would record or license clean multitrack engine audio, as the Ford v Ferrari team did with a real GT40.
