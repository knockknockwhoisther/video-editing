# Direction C — "THE SONG, RE-CUT"

> **Proof files (this folder)**
> - `ONE_LINE_P4_DIRECTION_C_PROOF_1080x1920.mp4`: the playable proof, 12.0 s.
> - `…_PROOF_PREMASTER_f32.wav`: **pre-master**.
> - `…_PROOF_POSTMASTER_f32.wav`: **post-master**.
> - `…_TIMELINE25s_PREMASTER_f32.wav`: the 25 s reel-aligned version.
> - `report_DIRECTION_C.json`.
> - `proof_C_spectrogram.png`.
>
> **Build:** `python3 scripts/direction_C.py`.
>
> **I have not listened to this.**
>
> **⚠ TEMP MUSIC.** This proof uses the supplied `gangsta_gangsta.mp3`. Its licence is unknown, and it is possibly a commercial recording (see `01_existing_mix_critique.md`). It is **for internal evaluation only and must not be published.** A final version needs a licensed track, or a commissioned track written to the same structure.

## 1. Creative thesis

Keep the energy the film was cut to, but stop *decorating* the song and start *editing* it.

In 2C the song plays as a continuous loop and effects are stacked on top. In C, almost every effect is removed and **the song itself becomes the sound design**:

- **The drop is a contrast.** Before it, the song is heard mono and band-limited, "through the page". A hand stops the platter one beat early. Then the song arrives full range and wide.
- **TIME RELIEF is tape.** The song slows to 0.30×, so its pitch falls about 21 semitones. The slats and corners gate it, like light through blinds. Then it rushes back at up to 2× speed and lands *exactly* back in sync with the picture. The measured drift is −0.03 ms, because the speed curve is solved so that its integral equals the 1.40 s of picture.
- **S7's cuts edit the song.** Each cut is a 35 ms hole, and the *same phrase plays again*: a beat-repeat on the cut grid (½ and ¼ beats). It is the blade passing the same point. The spine releases the loop, and the song jumps to where it really is.
- **THROTTLE is stripped** to drums and bass. The even visual energy gets an even groove with nothing on top.
- **The lock** is the song's own downbeat, cut short. Its reverb tail breathes out over the logo.

There is almost no foley: one paper fold, one latch.

## 2. Musical identity

| | |
|---|---|
| Style | Hip-hop / boom-bap groove (the supplied track), treated as a remix built from editing moves: varispeed, gating, beat-repeat, stem stripping |
| Instrumentation | The song (drums, bass, a gliding lead about 500–1,100 Hz, and possibly vocals; pYIN found voiced frames at 49%, which I cannot verify by ear) |
| Tempo | Song about 99.4 BPM (librosa) on the picture's 98.3 BPM grid. Every edit lands on the grid: the DROP is beat 8 and the LOCK is beat 36. |
| Harmony | The song's own. Chroma suggests a G♯/A centre. |
| Bass | The song's bass. No added sub. |
| Dynamics | From editing: the filtered intro, the dead beat, the full drop, tape-slow, stripped THROTTLE, the beat-repeat, the release. Proof spread is 20 dB. |
| Transitions | Musical edits, never effects |
| Silence | One beat before DROP; the 35 ms holes at the cuts; the end |
| Existing song | **Kept but transformed.** It is restructured, not looped. |
| Licensing | **Blocking.** Neither master nor publishing rights are known. Brand fit is questionable if the song is the suspected recording. |

## 3. Sonic material palette

| Material | Source | Treatment |
|---|---|---|
| Song, full | `gangsta_gangsta.mp3`, song 6.862 s = reel 0 (the 2C map) | Widened ×1.12–1.15 after the drop and the release |
| Song "through the page" | Same | Mono, HP 320 Hz / LP 2.4 kHz, −4 dB |
| Tape stop / tape slow / rush | Same | Sample-accurate varispeed with the integral solved to land in sync |
| Gates | Same | 12 ms (slats) and 9 ms (corners) dips, 1.5 ms ramps |
| Drums + bass | Same | HPSS (margin 3): percussive +3 dB + harmonic below 160 Hz |
| Beat-repeat | Same | The phrase starting at cut 1, replayed at each cut |
| Downbeat tail | Same | 0.28 s at the lock, LP 2.6 kHz, 3.4 s synthetic hall, wet only |
| Paper fold, latch, room | el01, el05, el10 | One each |

## 4. Sequence-by-sequence treatment (full film)

| Section | Music | FX | Transition | Intensity | Space | Heard | Deliberately NOT heard |
|---|---|---|---|---|---|---|---|
| **0–4.88 Opening + DROP** ▶ | The intro through the page (mono, band-limited). A 150 ms tape-stop at 4.27, one silent beat, then the **song full and wide on the DROP** | none | Contrast is the drop | 3 → 0 → 9 | Narrow → wide | The song "arriving" | Riser, reverse, sub, whoosh |
| **4.88–7.30 THE FOLD** ▶ | Song unaltered | **One real paper fold, crease on the wall** | — | 8 | Wide | The groove, plus one material moment | Whooshes on the truck and dive |
| **7.30–9.77 Chase + PORTAL** | Song. PORTAL: a 1-beat tape-stop into the portal, a restart on the downbeat. | none | Tape | 8 → 0 → 9 | Wide | The edit as event | Riser, crack |
| **9.77–12.30 Corridor** | Song, bass-heavy | none | — | 8 | — | — | — |
| **12.30–13.95 TIME RELIEF** ▶ | **Tape slows to 0.30×, gated by the slats and corners, rushes back to 2× and lands in sync at 13.70.** Whip = the song on the grid. | none | Varispeed | 8 → 3 → 9 | Same | Time bent audibly in the music itself | Sub swell, slat ticks, ratchets, whoosh |
| **13.95–17.40 THROTTLE** ▶ (head) | **Drums + bass only**; the lead and voice come back in over the section | none | Stem subtraction | 6, steady | Dry | An even groove for even picture | Rung ticks, pings |
| **17.40–19.23 Counter** | Full song returns. The last bar before S7 filters open. | none | — | 8 | Wide | — | Sub impact |
| **19.23–21.98 S7 THE CUT** ▶ | **Each cut = a 35 ms hole + the same phrase again (beat-repeat).** The spine releases the loop into the real song position. The pieces and ink are carried by the music. | none | The edit is the cut | 8 → 9 | Release widens | The music being cut | Blade, crack, ping, whoosh ×4 |
| **21.98–25.00 S8 LOCK** ▶ | **The song's downbeat, cut short, breathes out as a 3.4 s tail** | Quiet latch under the downbeat; room | Resolution by decay | 7 → 1 | Large, then room | The song exhaling | Sting, sub |

## 5. What the proof contains

| Proof time | Reel | Built |
|---|---|---|
| 0.00–0.87 | 3.40–4.27 | Song intro: mono, 320–2400 Hz, −4 dB |
| 0.87–1.02 | 4.27–4.42 | Tape-stop (150 ms) |
| 1.02–1.48 | → DROP | Silence |
| 1.48 | DROP | Song full range, ×1.12 width |
| 1.61–3.07 | fold | Real paper fold, crease on 6.47 |
| 4.40–4.70 | 12.00–12.30 | Song |
| 4.70–5.34 | 12.30–12.94 | Ramp to 0.30× then hold; slats gate it |
| 5.34–6.10 | corners → 13.70 | Corners gate it; rush to 1.99×; lands in sync (drift −0.03 ms) |
| 6.10–6.35 | whip | Song on the grid |
| 6.35–6.80 | THROTTLE | Drums + bass only |
| 7.20–7.33 | → cut 1 | Song |
| 7.33–8.70 | cuts 1–5 | 35 ms holes + beat-repeat of the cut-1 phrase |
| 8.70–10.08 | spine → LOCK | Song released at its real position, ×1.15 width |
| 10.08 | LOCK | Downbeat cut short + 3.4 s tail; latch at −30 dB; room |

**Measured (post-master):**
- −19.4 LUFS integrated; true peak −2.6 dBTP; no limiting;
- 400 ms RMS spread 20 dB;
- section RMS: opening −37, DROP −19, fold −20, TIME RELIEF −23, THROTTLE −23, cuts −23, lock −28 dBFS;
- no clicks detected.

## 6. Risks and open questions

- **Licence and brand fit**, as above. This is the decisive risk.
- **The tape rush is a recognisable DJ / trailer move.** At 2× it can tip into comedy. The proof caps it at 1.99× (the first draft solved to 3.1× and was rejected for that reason).
- **The song's own content.** Vocals, if present, collide with the copy rule (SPEED / TRAJECTORY / PRECISION / FULL THROTTLE / ONE LINE only).
- **Identity.** Even perfectly edited, the identity belongs to the song, not to ONE LINE or MotoGP.
