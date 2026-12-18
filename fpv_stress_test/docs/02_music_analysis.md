# Music analysis — "Zindagi Meri Dance Dance" (6:24.7)

I cannot listen to audio. Everything below comes from measurements: librosa beat tracking, onset strength, RMS, band energies (sub 20–150 Hz, mid, high), a harmonic/percussive split used as a vocal-energy proxy (harmonic 300–3400 Hz), chroma+MFCC structural segmentation, and mel spectrograms of the candidate windows. Scripts: `scripts/03_music_analysis.py`, `04_music_map.py`, `05_music_zoom.py`. Maps: `analysis/music_event_map_full.png` (whole song), `analysis/music_zoom_160_220.png`, `analysis/music_zoom_282_335.png`.

Tempo: ~107 BPM overall (median beat 0.558 s); locally 106 BPM in the chosen window (beat 0.566 s, 8-beat phrase 4.53 s). Disco-era production: four-on-the-floor kick, bass on every beat, bright synth/strings.

| Song time | Section (inferred) | Evidence |
|---|---|---|
| 0:00–0:26 | Intro, instrumental | Bass and percussion on, vocal proxy near zero |
| 0:26–0:27 | Short break | Percussion dip |
| 0:27–1:00 | Groove/verse A, low vocal | Steady RMS, low vocal proxy |
| 1:00–1:05 | Break | RMS and perc dip at ~60–65 s |
| 1:05–1:40 | Verse with vocal | Vocal proxy rises |
| 1:40–2:58 | Main vocal sections, highest RMS of first half | Vocal peaks 1:52, 2:12–2:17, 2:28 |
| **2:58–3:06.8** | **Break: bass removed, staccato stabs** | Sub band falls to ~0; 7 stabs one beat apart (178.33–181.73 s), then 4 hits two beats apart (182.43, 183.52, 184.64, 185.74) |
| **3:06.8** | **Drop** | Largest sub-band onset in the window (186.82 s), full kit returns |
| **3:06.8–3:24.9** | **Hook / chorus, strongest vocal energy in the song** | Vocal proxy 2.0–2.5 on alternating bars, highest in the file |
| 3:24.9–3:40 | Instrumental groove (vocal low, heavy bass) | Vocal proxy 0.4–1.0, sub band strong |
| 3:40–4:50 | Further vocal sections | Vocal peaks 3:50, 4:22, 4:47 |
| 4:54–5:08 | Ambient breakdown, no kick | RMS and perc collapse |
| 5:07–5:11 | Rising synth sweep (riser) | Diagonal glide in mel spectrogram |
| 5:11.5 | Second drop | Full re-entry |
| 5:46–6:10 | Fade-like outro | Vocal off, RMS falling |

## Chosen section: 2:58.2 → 3:38.5 (40.3 s of music)

Why: it is the only place where the song itself contains a **count-in**. The break's last four hits are evenly spaced two beats apart, exactly like a dance teacher's "five, six, seven, eight", and the drop that follows lands on the song's most energetic vocal hook. That gives the film a built-in dramatic shape: suspended stillness → release into motion. The alternative (4:54 breakdown → riser → 5:11 drop) has a longer, ambient opening and a less distinctive hook.

Film clock: film time = song time − 177.20 s (the song enters at film 1.00 s on a near-silent frame, song 178.20 s).

| Film time | Song time | Event |
|---|---|---|
| 0.00 | — | Pre-roll (ambience only) |
| 1.13, 1.79, 2.26, 2.86, 3.40, 3.97, 4.53 | 178.33 … 181.73 | Seven stabs, one beat apart |
| 5.23 / 6.32 / 7.44 / 8.54 | 182.43 / 183.52 / 184.64 / 185.74 | Count-in hits "5 6 7 8" |
| 9.63 | 186.82 | DROP, hook begins |
| 14.16 / 18.68 / 23.21 | | Hook phrase boundaries (8 beats each) |
| 27.74 | 204.94 | Hook ends → instrumental groove |
| 32.27 / 36.80 | | Groove phrase boundaries |
| 41.32 | 218.52 | Music out on a downbeat (hard stop, designed tail) |
| ~43.3 | | End of film |

Proposed duration: **about 43 s** (41.3 s of music plus a designed tail).

Potential ending points measured: 204.94 (end of hook, too early: 27.7 s film), 213.99 (film 36.8 s), **218.52 (film 41.3 s, chosen)**, 222.5 (vocal re-entry right after it, so cutting there would clip a new phrase).
