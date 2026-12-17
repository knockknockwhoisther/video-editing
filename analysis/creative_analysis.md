# Creative analysis: Superbike, 25-second performance film

All timings below were measured from the files, not estimated:
- The reference was analysed at its full 50 fps (`analysis/ref_frames/`, `analysis/ref_framestats.json`).
- The footage was inventoried shot by shot (`analysis/footage_inventory.json`, `analysis/footage_sheets/`).
- The music was analysed beat by beat (`analysis/music_analysis.json`, `analysis/beat_grid.json`).

---

## 1. Reference: what it does and why it works

The reference is a 22.2 s vertical event recap at 50 fps and about 136 BPM. Its subject is ordinary: crowds, a stunt cage, riders, stage sets. It feels premium because of **contrast management**. The edit keeps switching between opposites: strobe and stillness, monochrome and warm colour, full-frame and split-frame, live action and pure graphics. It never stays in one mode long enough for the eye to settle.

### A. Editing rhythm

| Time | Mode | What happens |
|---|---|---|
| 0.00–1.56 | **Strobe loop** | Six micro-shots of 6–10 frames each (0.12–0.20 s), all monochrome: stage, jacket print, an out-of-focus lattice, bikes passing, a gloved hand, the logo on gear. A 7-frame **black void** sits inside the loop. Then the **same loop plays again**: the repetition is deliberate. |
| 1.56–1.76 | Whip | A dark motion smear leads out of the monochrome. |
| 1.76–3.50 | Medium | Shots of 0.4–0.8 s. Colour arrives here (an overhead stage, desaturated, with red specks), then a cyan, overexposed shot of a sign with a **zoom-blur push into the lettering**, then a 1-frame inverted negative. |
| 3.50–7.40 | **Breathing** | Holds of 0.6–0.9 s (about 2 beats): the sphere at night, a rider framed *through* a hole in the cage, faces in the crowd. |
| 8.30–9.90 | **Kinetic POV** | One continuous 1.6 s rotating shot inside the lattice. The camera move itself is the energy; nothing is cut. |
| 10.0–11.7 | Holds | Wide stunt shots. Monochrome returns at night. |
| 11.84–12.94 | **Stacked triptych** | Three horizontal bands with hard edges and no borders. **Each band changes on its own timing** (every 4–10 frames), including 4-frame inverted flashes. The result is polyrhythmic. |
| 12.9–15.3 | Holds | A side-on rider leaping onto the bike, a breakdancer. |
| 15.4–16.0 | **Burst** | Four shots in 0.6 s: smear, cage-hole framing, invert, invert. |
| 16.0–17.0 | **Hero hold** | A low-angle, posed shot of two riders with arms crossed. This is the film's "portrait". |
| 17.0–18.3 | **Abstract interlude** | Lattice textures filmed as pure pattern, a rotation into a flat graphic texture. |
| 18.4–19.9 | Brand on live action | The logo sits centred over live crowd footage. |
| 19.9–22.2 | **Designed ending** | See section F. |

Takeaways:
1. Cut length is a **design variable**, not a constant. The cuts range from 3 frames to 1.6 s.
2. Fast passages are **loops and bursts with structure**, not random flicker.
3. Every burst is followed by a hold, and every hold ends in an interruption.
4. Strong onsets in the reference audio (2.44, 3.74, 7.22, 12.00, 15.05 s and so on) line up with the mode changes, not just with individual cuts.

### B. Transitions

- **Inverted negative frames** (1–4 frames) are the signature. They appear about 8 times (3.44, 8.08, 10.88, 12.24, 12.48, 14.96, 15.84, 15.92 and 19.94 s). Each one works as a visual hi-hat: an interruption, not a smooth blend.
- **Whip smears** at 1.6, 6.6, 7.2, 13.9 and 15.5 s are mostly real camera moves, used as transitions.
- **Zoom-blur** pushes into typography in the footage (2.9–3.1 s).
- **Overexposed bloom frames** (5.1 s, 11.76 s) blow out to white.
- **Hard cuts between monochrome and colour**, never a cross-fade.
- **No dissolves.** Nothing is smooth. The smoothness comes only from camera motion.

### C. Image treatment

- There are three distinct "looks", each tied to a section rather than to individual shots:
  - **Monochrome**: high contrast and grainy, with real blacks (0–1.6 s and 11 s).
  - **Cool and overexposed**: cyan-white, at 2.5–3.4 s.
  - **Warm amber/sepia**: lifted, matte blacks and creamy highlights, for most of the film.
- Faces and skin stay natural inside the warm grade.
- Grain is fine, and the blacks are slightly lifted, not crushed.
- Blur is used on purpose: the out-of-focus lattice and the smears.

### D. Graphic design

- There is **very little typography**. The graphic feeling comes from:
  1. **Lettering found in the footage**: a sign, a jacket print, the logo on gear, filmed as graphic objects.
  2. A small, persistent **corner logo** (top-left) until the logo takes over the centre.
  3. **Pattern as image**: the lattice textures are filmed so flat they read as graphics.
  4. **Geometric splits**: the triptych.
  5. A **designed end card** with brand tapes.
- The main motif is the **lattice / mesh**, which appears about 6 times. That repetition is what makes it a visual system rather than a montage.

### E. Composition

- **Framing through foreground objects**: the cage hole, a head in the foreground.
- **Low angles** for heroes, **overhead** for scale.
- **Full-frame against partial-frame**: the triptych is the one moment the frame splits.
- **Deliberately abstract frames** (blur, pattern) let the eye rest between legible shots.

### F. Ending (measured at 50 fps)

1. 18.4–19.9 s: the logo is held **over live footage**, so the brand belongs to the world.
2. Frames 997–999: **3-frame inverted negative** of that composition.
3. Frames 1000–1002: black with **only part of the logo** ("GROUND"), **in the wrong colour** (cyan). This is a glitch-reveal.
4. Frame 1003: the full logo snaps in. **Brand tapes slide in from the edges within about 7 frames**, then drift slowly to the end (2.1 s hold).

**Why it works:** the logo is *built* through interruption (live, then negative, then partial, then whole) rather than faded in. The tapes give the static logo a last bit of motion.

---

## 2. Previous edit (`superbike_reel_25s`): strengths and weaknesses

**What worked:**
- The beat sync is correct and the export spec is right (1080×1920, 30 fps, −14 LUFS, exactly 25.000 s).
- The subject-aware crop kept bikes in frame.
- The checkered-tape end card hints at a brand system.

**What failed, compared with the reference:**

| Problem | Effect |
|---|---|
| Uniform cutting: about 43 shots, almost all 1 beat long | No breathing, no bursts, no arc. It reads as a template reel. |
| A random grade cycle per shot | No visual system. Colour changes mean nothing. |
| Heavy vignette and crushed shadows | Muddy, cheap-looking processing. |
| A single full-frame layer throughout | No layering, splits or graphics. The "footage is the whole video" trap. |
| No typography | Nothing graphic-led. |
| Random shot selection | No story, no protagonist, no use of the start, crash or podium. |
| Transitions applied uniformly | Effects used as decoration instead of punctuation. |
| No sound design | Only the music. |
| Music entered mid-phrase (42.8 s) | No hook: the most powerful moment in the song (the drop) went unused. |
| End card was a fade-in on black | Generic, exactly what the brief warns against. |
| Full-height crops of 640×268 footage | A 7× upscale on every shot, so it looked soft throughout. |

---

## 3. Source footage

- 640×268, 24 fps, 15:13. It's "15 minutes of raw superbikes": telephoto race coverage from Barber, Road Atlanta, Road America, Virginia, Mid-Ohio, COTA and New Jersey, with natural engine audio.
- **Excluded:**
  - burned-in titles and location captions: 4–29 s ("48FILMZ PRESENTS", "15 MINUTES…", "BARBER"), 142–145 s, 328–331 s, 434–437 s, 570–573 s, 683–687 s and 792–795 s
  - the end credit (907 s onward)
  - shots with prominent sponsor banners as their main subject (SCAG at 416–424 s)
- **The resolution is the main constraint.** A full-height 9:16 crop uses only about 150 of the 640 source pixels across. The design answers this rather than fighting it:
  - Shots with **lots of detail** are shown as **full-width horizontal bands**. A 1080-wide band is only a 1.7× upscale and keeps the whole 2.39:1 frame.
  - **Full-height crops** are kept for shots that are **soft by nature**: fly-bys with motion blur and whip smears, where low resolution doesn't show.
  - Large typography and clean vector graphics carry the "sharp" information in the frame.

### Shot inventory: selected material (verified frame by frame; `analysis/footage_sheets/candidates.jpg`)

| ID | Source (s) | Content | Use |
|---|---|---|---|
| F01 | 263.5–264.3 | Red flag waved at the grid | Monochrome with the red flag kept in colour (selective colour) |
| F02 | 269.8–270.4 | Grid, riders on the line, #6 centre | Tension |
| F03 | 279.2–281.6 | **Launch**: the grid leaves, the last bikes fly past | The drop |
| F04 | 149.6–150.6 | Crew hands on the #6 bike, rider seated | Monochrome detail |
| F05 | 449.4–450.0 | **Exhaust flame** while leaning (peak at 449.70) | Freeze and flash moment |
| F06 | 447.2–448.3 | Bike fills the frame, a natural blur fly-by | Motion transition |
| F07 | 488.0–490.6 | **#6 leaning into a yellow kerb**, getting closer | Hero |
| F08 | 244.0–248.6 | #6 leaning, pushing toward the lens | Hero |
| F09 | 630.0–636.0 | Rear view, lean onto a red/white kerb | Build |
| F10 | 43.6–48.4 | **#6 leading** a two-bike battle, side by side | Layered / echo |
| F11 | 666.0–674.0 | Three-bike battle onto a kerb | Layered |
| F12 | 101.4–103.2 | Rain: two bikes with spray | Triptych band |
| F13 | 112.0–116.8 | Rain: Honda rider in spray, coming closer | Triptych band |
| F14 | 127.6–131.2 | Rain: blue bike with a rooster-tail spray | Triptych band |
| F15 | 509.6–510.6 / 649.6–650.6 / 753.4–754.6 / 855.6–856.6 / 885.6–886.8 | Five close fly-bys | Climax burst |
| F16 | 766.0–767.4 | Battle into the corner (red, blue, yellow #) | Crash setup |
| F17 | 767.4–769.2 | Natural whip pan as a bike passes the lens | Crash transition |
| F18 | 769.2–771.6 | **Crash**: rider tumbling, bike sliding | Freeze, halftone, tracking ring |
| F19 | 617.6–622.0 | Knee-down close-up, passing the lens | Climax |
| F20 | 719.0–724.4 | **#6 coming straight at camera** | Climax |
| F21 | 808.0–814.0 | Red Honda leaning, kerb | Build alternate |
| F22 | 902.2–906.6 | **#6 on the podium**: bike #6, plaque, crowd | Hero portrait before the logo |

**Footage audio:** natural engines (−14 LUFS around the start). It covers idle harmonics on the grid (264–279 s), a broadband launch roar (279.5 s onward) and doppler pass-bys. That's real sound-design material.

---

## 4. Music: "Gangsta Gangsta"

- **98.28 BPM.** One beat is 0.6105 s and one bar is 2.442 s. The grid was fitted to the snare hits.
- The **intro (0–11.7 s) has no bass**: a spoken/sample intro with mid-range only. **The bass and drums drop at 11.746 s.** This is the biggest change in the song (novelty score 2.0, against 0.2–0.9 everywhere else).
- **Chosen window: 10.525 s → 35.525 s of the song**, 25.000 s long. The reel opens on two beats of the bass-less intro (tension), and the **drop lands at 1.221 s**. That's the hook.
- **Bar downbeats in reel time:** 1.221, 3.663, 6.105, 8.547, 10.989, 13.431, 15.873, 18.315, 20.757, 23.199.
- Within the window:
  - Bars 1–3 have full bass.
  - Bars 4–5 (reel 8.5–13.4 s) have noticeably **lighter low end** while the hi-hats rise. This is the natural place for the experimental, layered section: the music opens up and leaves room for the visuals.
  - Bars 6–8 return to full energy for the climax.
  - The bar at reel 20.76 s is where the brand ending starts. The final downbeat at **23.199 s** is the logo slam.

---

## 5. Creative direction: "#6: FROM THE GRID"

**Idea:** one rider (#6) from red flag to podium, told in the reference's grammar. Tension, then a hard launch, then controlled lean, rain, battle, chaos, triumph, and finally the brand.

### Design system

- **Motif: the shard.** The MotoGP mark is made of slanted checker **parallelograms**. That exact slant (about 62°) and shape become the film's geometry:
  - **Shard masks** that cut footage into slanted panels
  - **Shard wipes** for transitions
  - **Shard speed-lines**
  - The **ending**, where shards carrying footage assemble *into* the logo

  This plays the role of the reference's lattice: one repeated motif that turns the edit into a system.
- **Typeface:**
  - **Anton** (condensed, heavy) for 4 kinetic words only.
  - **JetBrains Mono** in tiny sizes for technical micro-labels: frame counter, source timecode, the rider number "#6". Nothing invented: no specs, no claims, no slogans.
- **Copy (4 moments only):** FULL THROTTLE (the drop), CONTROL (the lean), PRECISION (the rain), NO LIMITS (the climax).
- **Colour, one look per section:**
  - **MONO**: rich black-and-white with real blacks (not crushed), with only *race red* kept.
  - **HEAT**: warm amber highlights, neutral shadows, natural bike colours.
  - **STEEL**: cool, desaturated, for the rain.
  - The one graphic accent colour is **MotoGP red (#E1063C)**, plus white and black.
- **Interruptions** (the reference's signature): 1–2-frame **inverted negatives** and 1-frame **white bloom**, used sparingly and only on musical accents.
- **Texture:** fine grain everywhere, **halftone** only on the crash freeze, a single **film-burn** at the transition into the ending.
- **Layout vocabulary:** full-frame vertical (for blur-heavy shots only), **full-width bands** (detail shots), the **triptych** (rain), **shard masks**, **freeze in a shard window** (hero), and full-screen **type panels**.
- **Corner mark:** a small logo at top-left plus a mono frame counter, like the reference's persistent watermark. It disappears when the logo takes the centre.

### Sound

- **The music is the foundation**, with a 2 dB lift and no clipping.
- **The real engine audio from the footage** provides the grid idle under the intro, the launch roar on the drop, doppler pass-bys on 3–4 fly-bys and the crash tumble.
- **Designed SFX, synthesised and placed sparingly** (about 12 events in 25 s):
  - a riser into the drop
  - sub impacts on the drop and the logo slam
  - shutter ticks on freeze frames
  - two whooshes on shard wipes
  - a reverse impact into the ending
  - a short distortion burst on the crash
- **One deliberate breath:** on the crash freeze the music is low-pass filtered for one beat, then slams back.
- The music stops hard on the final downbeat (23.199 s), and the logo is held over the sub-impact tail.
