# Direction B — "THE DRAWING ROOM"

> **Proof files (this folder)**
> - `ONE_LINE_P4_DIRECTION_B_PROOF_1080x1920.mp4`: the playable proof, 12.0 s.
> - `…_PROOF_PREMASTER_f32.wav`: **pre-master**.
> - `…_PROOF_POSTMASTER_f32.wav`: **post-master** (the audio in the MP4).
> - `…_TIMELINE25s_PREMASTER_f32.wav`: the 25 s reel-aligned version (only the proof windows are built).
> - `report_DIRECTION_B.json`.
> - `proof_B_spectrogram.png`.
>
> **Build:** `python3 scripts/direction_B.py`.
>
> **I have not listened to this.** Descriptions are of what was built and measured.
>
> **This proof is about 4.5 dB quieter than A and C by design** (−23.9 LUFS against about −19.5). Turn it up to compare fairly.

## 1. Creative thesis

The film's look is editorial: warm paper, a red pen line, precise type, a drafting table. B takes that literally. **Precision sounds like quiet.**

- The soundtrack lives in a room: a pen, a sheet of paper, a blade through card, a chronograph, a steel latch, one felt piano.
- Everything is close and dry, as if heard from a few centimetres away.
- Scale is not made with impacts. It comes from **space**. When the page becomes a 3D world at the DROP, the *room* opens: the dry desk becomes a 2.6 s hall. The brand world closes it back to a warm 1.2 s room.

A five-note motif (A–E–B–C♯–E) is assembled one note at a time across the film:

- the DROP gives the first note, and the wall the second;
- TIME RELIEF holds the third;
- the six cuts of S7 reveal the motif in full;
- the lock resolves it.

The machine is heard **once**: far away, behind a wall, at the word THROTTLE. Restraint makes that the most powerful engine moment in the film.

## 2. Musical identity

| | |
|---|---|
| Style | Chamber minimalism plus close-miked foley. The "piano and objects" lineage. The pulse is a real chronograph. |
| Instrumentation | Felt piano (one generated note, re-pitched); chronograph; pen; paper; scalpel; steel latch; room tone. One distant engine. |
| Tempo | 98.3 BPM. Quarters before the drop, 8ths in the chase, 16ths at the catch-up, nothing in TIME RELIEF and S7. |
| Harmony | A major / Lydian colour. Motif A2–E3–B3–C♯4–E4. The ink fills end on an unresolved B4 (the 9th). The lock chord is A2–E3–A3–C♯4. |
| Bass | Almost none. The piano's A2 is the lowest musical event. **There is no sub in the film.** |
| Dynamics | The widest of the three directions. Proof 400 ms RMS spread is 26 dB; section RMS runs from −37 dBFS to −22 dBFS. |
| Transitions | Space changes (desk → hall → black anechoic → brand room) and the pulse changing subdivision |
| Silence | Used most of all here. One beat before DROP (the pen lifts, the clock stops). Near-silence at the start of TIME RELIEF. After the spine. After the lock. |
| Existing song | **Replaced.** |
| Licensing | No song. ElevenLabs output is covered by the subscription. The far engine is footage audio (licence unknown). A production version would use a recorded piano and recorded foley. |

## 3. Sonic material palette

| Material | Source | Treatment |
|---|---|---|
| Pen on paper | el03 | Continuous line (close, panned with the line). Single strokes for corners and ink. A fast flick for the whip. |
| Paper fold | el01 | The real lift-and-fold. The crease transient sits exactly on the wall (6.47). Tiny snippets become the slats and the pieces. |
| Blade through card | el02 | The six S7 cuts; the full drawn slice is the spine |
| Chronograph | el06 | Single ticks: the film's pulse, re-timed to the grid. Pitched up ×1.6–1.85, they become type-set clicks. |
| Felt piano | el04 (measured f0 119.4 Hz) | Re-pitched by resampling to each motif note |
| Steel latch | el05 | The lock |
| Engine (once) | Footage 720.9 s | Low-pass 420 Hz, high-pass 70 Hz, hall reverb. "Behind a wall." |
| Rooms | Synthetic IRs | Desk 0.35 s, hall 2.6 s, brand 1.2 s, and "none" for THROTTLE |

## 4. Sequence-by-sequence treatment (full film)

| Section | Music | FX / foley | Transition | Intensity | Space | Heard | Deliberately NOT heard |
|---|---|---|---|---|---|---|---|
| **0–4.88 Opening + DROP** ▶ | Chronograph quarter notes; the pen draws the line. At 4.27 the pen lifts and the clock stops. DROP: **motif note 1, A2**. | Pen | **One beat of silence, then the room opens** | 2 → 0 → 5 | Desk (0.35 s) → hall (2.6 s) | A pen, a clock, a held breath, a felt note | Any impact; any bass |
| **4.88–7.30 THE FOLD** ▶ | Wall = **motif note 2, E3**. The clock returns in 8ths. | Real paper fold, panned L→R with the truck, crease on the wall. Three tiny type-set clicks as ONE lands. | Paper becomes architecture | 5 | Hall | Paper as an object at architectural scale | Whoosh on the truck |
| **7.30–9.77 Chase + PORTAL** | 8ths continue; the pen races with the line | Pen | PORTAL: the clock stops for 0.3 s; one page turn | 5 → 2 → 5 | Hall → corridor (shorter, brighter) | The line's speed as the pen's speed | Riser before the portal |
| **9.77–12.30 Corridor** | 8ths, the pen at full speed | Pen | — | 5 | Corridor | — | — |
| **12.30–13.95 TIME RELIEF** ▶ | **Everything stops.** Line top (12.50): **motif note 3, B3**, hung in the hall. The catch-up brings the clock back in 16ths. | 7 paper flicks on the slats (falling); 12 pen strokes on the corners; one fast pen flick for the whip | Suspension through subtraction | 5 → 1 → 4 | Hall, very wet | One note in a large space | Sub swell, ratchets, whoosh |
| **13.95–17.40 THROTTLE** ▶ (head) | One dry tick, then **the only engine of the film**, far behind a wall, slowly rising across the section. The piano is silent. | none | The type world is anechoic: no room at all | 2 → 5 (one slow swell) | None, then distant | The machine, withheld until now | The clock (it stops here), busy rung ticks |
| **17.40–19.23 Counter** | The clock returns in quarters and accelerates to 8ths into S7 | Pen drawing the diagonals | — | 4 | Brand room arriving (1.2 s) | Anticipation through tempo | Riser |
| **19.23–21.98 S7 THE CUT** ▶ | **Each cut reveals the next motif note: A2 E3 B3 C♯4 E4.** The motif is assembled by cutting. Ink fills: A3 C♯4 E4 B4 (unresolved). | Real blade through card ×5; the full drawn slice for the spine, then silence; 4 card slides for the pieces; pen dabs on the ink | The cut is a sound *and* a note | 6 → 2 → 3 | Brand room | A melody made of cuts | Crack, ping, synthetic slice |
| **21.98–25.00 S8 LOCK** ▶ (to 23.90) | **Resolution chord A2–E3–A3–C♯4, struck softly** | Steel latch on the lock; room; one last tick on the slate | The case closes | 3 → 1 | Brand room → room tone | A cadence and a latch | Sting, sub, riser |

## 5. What the proof contains

| Proof time | Reel | Built |
|---|---|---|
| 0.00–0.87 | 3.40–4.27 | Pen draws (close, dry); chronograph ticks at 3.66 and 4.27; room tone |
| 0.87–1.48 | 4.27–4.88 | **Near-silence** (room only) |
| 1.48 | DROP | Felt piano A2 in the 2.6 s hall; hall air at −44 |
| 1.94–2.08 | ONE letters | 3 type-set clicks |
| 1.61–3.07 | fold | Real paper fold, crease on 6.47 |
| 3.07 | wall | Piano E3 |
| 3.32–4.00 | 6.72–7.40 | Ticks in 8ths |
| 4.40–4.70 | 12.00–12.30 | Ticks in 8ths, fast pen |
| 4.70–4.90 | 12.30–12.50 | **Silence** |
| 4.90 | 12.50 line top | Piano B3, very wet |
| 4.95–5.14 | slats | 7 paper flicks, falling |
| 5.34–5.71 | corners | 12 pen strokes |
| 5.60–6.10 | catch-up | Ticks in 16ths |
| 6.08 | whip | Pen flick |
| 6.35 | THROTTLE | One dry tick, then the engine far behind a wall |
| 7.33–8.25 | cuts 1–5 | Blade + motif notes A2 E3 B3 C♯4 E4 |
| 8.70 | spine | Full drawn slice, then silence |
| 8.78–8.96 | pieces | 4 card slides |
| 9.32–9.68 | ink | Piano A3 C♯4 E4 B4 + pen dabs |
| 10.08 | LOCK | Latch + chord A2 E3 A3 C♯4 |
| 11.13 | slate | Last tick |

**Measured (post-master):**
- −23.9 LUFS integrated; true peak −3.0 dBTP; no limiting;
- 400 ms RMS spread 26 dB;
- section RMS: opening −35, DROP −22, fold −30, TIME RELIEF −27, THROTTLE head −38, cuts −26, lock −30 dBFS;
- no clicks detected.

## 6. Method

- **Piano notes** are the single generated el04 note, resampled. Resampling also shortens or lengthens the decay (upper notes decay faster, as on a real piano).
- **Pitch.** The source's fundamental was measured at 119.4 Hz, by peak-picking the partials (119.5 Hz with an octave at 238.4 Hz). Absolute tuning may be off by a few cents.
- **Reverbs** are synthetic stereo IRs (`proof_lib.ir`) with frequency-dependent decay and early reflections.
- **Levels and trim.** Source clips are level-matched before placement. One identical bus trim (−7.19 dB) sets the pre-master peak to −3.0 dBFS.

## 7. Risks and open questions

- **Too quiet for a sports brand?** B trusts restraint. On a phone speaker the quiet passages may disappear. The full design would need a careful translation check.
- **Piano realism.** A generated note re-pitched over 2.3 octaves may sound sampled. A production version records a real felt piano and real foley.
- **The engine once, far.** This is a bold brand choice. It could read as "not a motorsport film" to some viewers.
- **Generated foley.** The prompts asked for realistic materials. I measured them (onsets, spectra), but I cannot confirm by ear that they sound real.
