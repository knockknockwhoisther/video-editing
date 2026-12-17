# ONE LINE — Phase 4 · Sources, generation log and licensing

## 1. Generated audio (ElevenLabs)

- **Model:** `eleven_text_to_sound_v3`, through the ElevenLabs creative flow `96yGdtOE8m5G44GIUyjW` ("ONE LINE Phase 4 sound proofs").
- **Settings:** prompt influence 0.3 (default); loop off; one generation per prompt. No prompt was retried.
- **Date:** 2026-12-17.
- **Format:** downloaded as delivered: MP3, 44.1 kHz stereo. Decoded to 48 kHz float for use.

| File | Generation id | Duration | Credits | Prompt |
|---|---|---|---|---|
| `elevenlabs/el01_paper_fold.mp3` | M85FcvCbrTsfLrSN2eNN | 3.0 s | 5.0 | A single sheet of heavy cartridge paper slowly lifted and folded by hand, one crisp crease pressed flat, close dry recording in a quiet room |
| `elevenlabs/el02_scalpel_card.mp3` | 9fBhxpA04zpZbSFJwptU | 1.5 s | 2.5 | A sharp scalpel blade drawn once through thick mounting card on a cutting mat, one clean decisive slice, close and dry |
| `elevenlabs/el03_pen_line.mp3` | cdYHU4VY2eJYhi99oydS | 5.0 s | 8.3 | A fine steel pen nib drawing one long unbroken line across heavy paper, steady fast stroke, close-miked, dry, quiet room |
| `elevenlabs/el04_felt_piano_note.mp3` | c16CEqaMGz2whmZtvFBp | 4.0 s | 6.7 | One single soft note on a felted upright piano, middle register, gentle hammer, long natural decay, close intimate recording, nothing else |
| `elevenlabs/el05_steel_latch.mp3` | JEVgyhyDaBZ90HrJufUx | 1.5 s | 2.5 | A heavy precision steel instrument case latch snapping shut once, solid metal click with a short low resonance, close and dry |
| `elevenlabs/el06_chronograph_tick.mp3` | dKtDD9qszwLd5U3NMFBD | 4.0 s | 6.7 | A brass mechanical chronograph stopwatch ticking steadily, very close, dry, quiet room |
| `elevenlabs/el07_exhaust_cooling.mp3` | c0P3okchjH2UPWZzgGJS | 5.0 s | 8.3 | Hot motorcycle exhaust pipe ticking and pinging as the metal cools after the engine is switched off, sparse metallic ticks, quiet concrete garage |
| `elevenlabs/el08_engine_fullthrottle.mp3` | lIZ9tzFTCqnKd49YuCqP | 5.0 s | 8.3 | High-revving four-cylinder racing motorcycle engine held at full throttle on a dyno, steady sustained scream, close exhaust microphone, no wind |
| `elevenlabs/el09_engine_idle_cut.mp3` | vxxBpEV3GapdAGcPH7ry | 5.0 s | 8.3 | Racing motorcycle engine at idle in a pit garage, two sharp throttle blips, then the ignition is cut and the engine stops, close |
| `elevenlabs/el10_studio_roomtone.mp3` | WFjrPUGYgb9NPVqv2czZ | 6.0 s | 10.0 | Quiet empty architect's studio at night, faint air, distant soft hum, no events, very low level room tone |
| **Total** | 10 generations | 39.0 s | **≈ 66.6 credits** | Account: Creator tier. 6,422 of 131,000 credits were used before this phase. |

**Measured properties.** Their analysis is in `audit/elevenlabs_sources_overview.png`.

- el04: fundamental 119.4 Hz.
- el08: fundamental 129.3 Hz, steady from 1.05 to 2.40 s.
- el09: the engine stops at about 4.2 s.
- el06: a tick about every 0.25 s.
- el03: the pen sounds as a series of strokes (about 0.17 s apart) rather than one continuous line. The proofs use it both ways.

**Licence.** ElevenLabs' published terms grant commercial use of generated sound effects to paid-plan subscribers. The account is on a paid tier (Creator). **I have not re-verified the current terms text in this session.** Confirm the terms before any public release.

**Perception caveat.** I cannot hear these sounds. Their realism is unverified.

## 2. Footage audio

`source/footage/superbike_footage_640x268.mp4`, the audio track (AAC 44.1 kHz stereo, 913 s). It is the same source the 2C engine beds used.

| Used at (source s) | Where | Direction |
|---|---|---|
| 112.6–114.8 | Distant engine before the DROP | A |
| 720.9–722.5 | The one far engine at THROTTLE | B |

**Licence status: unknown** (as for the footage itself; see the Phase 1 and Phase 2 footage registry).

## 3. Music

`source/audio/gangsta_gangsta.mp3`: user-supplied, 336.9 s, licence unknown. The filename and length are consistent with a commercial recording (N.W.A, 1988), but this is **unverified**. It is used **only in Direction C**, as TEMP music. That proof must not be published. A or B need no music licence.

## 4. What was not used

- The 2C mix and the 2C stems are not used in any proof. They were only read for analysis, and they are unchanged.
- No other external sound libraries were used. No music was generated.
- All synthesis (combs, reverbs, firing trains) is code in `scripts/proof_lib.py`.

## 5. Integrity

| Item | Check |
|---|---|
| Approved baseline picture | Read only. MD5 `06c4e8b48cb26097eccdf00c6c0f3d1f`, re-checked at the end of Phase 4. |
| 2C mix | MD5 `09690bf2…` (unchanged, see `README.md`) |
| Stems | Unchanged |
