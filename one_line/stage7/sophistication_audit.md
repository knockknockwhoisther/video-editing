# ONE LINE: Stage 7 sophistication audit

- **Film audited:** `final/one_line_superbike_final.mp4` (v1). It is untouched; all Stage 7 work happens in `film7/` and `stage7/`.
- **Viewing method:**
  - The complete film, sampled at 5 fps: `stage7/audit/final_v1_every_0.2s.jpg`, 125 frames.
  - Engine re-renders of single frames from the Stage 5 code (`film/`), to check layer order and edges at full detail.
  - The Stage 5 QA strip and jump scan.
- **Limitation:** I cannot listen to audio. Sound observations come from the mix design (`film/sound.py`) and loudness and RMS measurements only.

---

## Summary

**Macro diagnosis.** The idea and the continuity work: one red line, four worlds and matched-frame seams. Three things hold the film at about 6.5/10:

- **Information density collapses in long stretches:**
  - 0–4.0 s: the page is almost static, about 16% of the runtime.
  - 6.0–9.4 s: the floor shows the same type of shot repeatedly under an empty paper sky, with the top 40% of the frame unused.
  - 9.6–12.0 s: a flat black corridor of identical panels.
  - 13.0–14.2 s: a flat THROTTLE seen from above.
  - 22.4–25.0 s: a static end card.
- **Motion has one character.** Almost every move (hinges, type, crops, wipes) is the same expo-out ease of 0.4–0.5 s. Nothing anticipates, overshoots, settles or lags, so the film reads as one system applied repeatedly.
- **Materials are flat.** Paper is a flat colour, black is flat black, and footage planes are pasted rectangles. Nothing ties the objects to the ground they stand on except one very soft shadow in the paper world.

**What stays untouched**, because it is strong:

- the line's route and every matched seam (page→floor tilt, the visor portal, the crest, the counter pass, C→D handover);
- the visor portal, including its real 300 ms silence;
- the S6 counter pass;
- the S7 orbit and shard flashes;
- the logo geometry and the lock on the music cut;
- the palette and the type families.

## Opportunities

Each opportunity lists: **Now**, what is there; **Insufficient**, why it falls short; **Proposal**; **Implementation**; and **Benefit**. A marker shows status after Iteration 1:

- ✅ implemented in Iteration 1
- ◐ partly implemented
- ○ planned for a later iteration

### MACRO

**1. The opening four seconds are static (S1, 0–4.0 s)** ✅
- **Now:**
  - The camera holds over the page.
  - ONE fades its tracking in.
  - The line draws over FIG. 1 while four tick labels type on.
- **Insufficient:**
  - It is the first impression, and 16% of the film shows one composition with one event: the line moving slowly.
  - Nothing happens in parallel and there is no hierarchy of time.
- **Proposal:** run several things at once, each at its own speed:
  - The word is built letter by letter.
  - A loupe tracks and magnifies the contact patch.
  - On each beat, a frame-by-frame inset is pulled out of the photo by a leader line.
  - The camera lands on the page.
- **Implementation:** `film7/page7.py`:
  - `one_items`: per-glyph springs clipped to a slot above the baseline, plus a baseline rule drawn across.
  - `loupe_items`: a ×2.1 re-composite of footage and line, clipped to a circle, following a lagged average of the head.
  - `inset_items`: elbow leaders drawn on with `trim`, with insets opening on springs. Each inset is a crop of about 84 source pixels around the tracked contact point at that beat's source time.
  - `cam_A`: spring landing (dist +240 → 0).
- **Benefit:** an editorial page that works like a lab report coming alive. Several layers of information move at different rates, and the eye has more than one thing to read.

**2. Mid-film density sags: S2/S3 repeat one composition and leave the sky empty** ◐
- **Now:** figures stand along the line one after another, all identical in size, timing and treatment. The upper 40% of the frame is blank paper.
- **Insufficient:** repetition without development, and an unused part of the frame.
- **Proposal:** each figure stands on its own spring and raises a callout on a hairline into the sky (FIG. n / SRC / 0.90×). Each card gets a paper mount. Dashed echo rules shadow the red line on the floor.
- **Implementation:**
  - `page7.fig_theta`: 8 springs with distinct frequency and damping.
  - `page7.mount`.
  - `page7.callout_items`: on the hinge plane, so callouts rise with the card and overshoot with it.
  - `page7.echo_items`: dashed offset polylines, drawn 0.22 s behind the head.
- **Benefit:** the upper frame is now used, the floor reads as a drafted plan, and each card has its own character.
- **Remaining for Iteration 2:** a far layer (out-of-focus large figures or type) to give the sky real depth.

**3. Motion has a single character throughout** ◐
- **Now:** `seg(..., ease_expo_out)` with 0.4–0.5 s durations for hinges, type, crops and labels.
- **Insufficient:** uniform curves flatten the hierarchy. Heavy and light things move identically.
- **Proposal:** a motion vocabulary:
  - damped springs for physical objects, with stiffness tied to mass;
  - back-out for small UI marks;
  - lagged follow (moving average) for instruments that track;
  - stroke-on (arc-length trim) for drawing.
- **Implementation:** `stage7/lib7/comp7.py` `spring()`, `back_out()`, `trim()`. Applied in Iteration 1 to:
  - the letters of ONE;
  - the LINE hinge;
  - the S2/S3 figures;
  - the THROTTLE letters;
  - the insets;
  - the registration marks.
- **Benefit:** objects get weight. Large letters land heavily; small marks snap.
- **Remaining:** the S7 shard choreography still uses expo curves (Iteration 2).

**4. Long holds with no camera life: the end card (22.4–25.0 s)** ✅
- **Now:** after the lock the frame is completely static for 2.6 s.
- **Insufficient:** the ending of a film about a line in motion is the stillest moment in it.
- **Proposal:**
  - The camera keeps travelling with a slow push, so the grid wall parallaxes.
  - The plate is mounted as the film's last figure: crop marks drawn on corner by corner, registration targets on springs, and "FIG. 11", bookending FIG. 1.
  - In the final second the hairline runs on out of the right edge of the frame: the line continues.
- **Implementation:** `film7/mark.py`:
  - `camera()` push of 5%;
  - `plate_items()`;
  - hairline extension (expo-in) on the last 0.85 s.
- **Benefit:** the ending keeps moving and closes the editorial loop.

**5. Material is the same everywhere: flat paper, flat black** ◐
- **Now:** paper is `#EEECE6` flat. Black is flat `#0E0E0E` with a faint grid.
- **Insufficient:** each world should have its own surface. The brief asks for no generic presets.
- **Proposal:**
  - Paper worlds: a tileable fibre/tooth texture, mip-mapped so it does not shimmer at grazing angles.
  - Black worlds: a glass floor with a soft planar reflection of everything standing on it.
- **Implementation:**
  - `comp7.paper_tile` / `PaperFloor` (FFT-filtered noise: mottling, directional fibres, tooth).
  - `comp7.mirror_items` / `glass_floor` / `render_over`: the scene mirrored through y = 0, blurred, with falloff.
  - Used in S1–S3 (ground), S4/S5/S6 (glass) and S8 (paper far plane at 40%).
- **Benefit:** the floor becomes a surface you could touch, and the black world gains depth and light.
- **Remaining:** the glass reflection is uniform. Roughness variation and a light pool are planned for Iteration 3.

### MESO

**6. Painter's order: grid rules are painted over standing objects (S2/S3, S5)** ✅ *(defect present in v1)*
- **Now:** in v1 the floor grid's sort anchor falls behind the camera during the chase. Its rules are painted over the standing figure cards at 6.0–8.4 s, and over the flat THROTTLE letters at 13.4–14.4 s.
- **Insufficient:** a technical flaw. Fine lines cross the footage and type, which reads as "unfinished".
- **Proposal:** floor-lying paths sort as ground but are still fogged at their real depth.
- **Implementation:** `page7.FloorPath` / `floorize()`, applied to the paper grid and the type-world grid.
- **Benefit:** the cards and letters sit on the floor instead of behind a mesh.

**7. FIG. 1 is a pasted rectangle** ✅
- **Now:** the photograph is flush with the page, with crop marks only.
- **Insufficient:** no edge, no thickness, no lift.
- **Proposal:** a mounted print: hairline edge plus a soft lift shadow toward the light's direction.
- **Implementation:** `page7.mount_items`.
- **Benefit:** a physical object on paper. Subtle, but it changes how the page reads.

**8. The tracked data is shown once, at one scale** ✅
- **Now:** the line and four tick time-codes.
- **Insufficient:** "tracked frame by frame" is claimed in the caption but never shown.
- **Proposal:** a magnifier (scale 2) and four source-frame insets, one per beat, each centred on the tracked contact point.
- **Implementation:** see item 1. The caption moves under the inset row so the leaders do not cross the text.
- **Benefit:** a typographic and photographic relationship. The caption becomes true on screen.

**9. THROTTLE overhead (13.0–14.2 s) is a flat word on black** ✅
- **Now:** the letters lie on the floor as flat paper fills until they hinge up.
- **Insufficient:** the most "architectural" word in the film is presented without its construction.
- **Proposal:**
  - The word is drafted: baseline, cap and underline rules and advance lines are ruled on the floor, then outlines stroke on letter by letter.
  - A fill sweeps the word from the side the line enters, with a soft leading band.
  - When the letters stand, their footprints stay on the floor plan.
- **Implementation:** `film7/typeworld.py` `plan_items`, `flat_letter_items` and the footprint FloorPaths.
- **Benefit:** typography as architecture, shown as a plan becoming a building.

**10. THROTTLE letters hinge with one curve** ✅
- **Now:** expo-out 0.42–0.55 s each.
- **Insufficient:** eight identical motions in a row.
- **Proposal:** a spring per letter. The T and O are heavy and damped; L and E are light and overshoot past vertical.
- **Implementation:** `typeworld.T_SPRING`.
- **Benefit:** a cascade with character instead of a mechanical sequence.

**11. The black worlds have no light relationship between objects and ground** ✅
- **Now:** wall panels, the exit window and the standing letters float on flat black.
- **Insufficient:** no contact, no depth cue beyond fog.
- **Proposal:** planar reflection on a glass floor (see 5). The standing extruded letters and footage faces reflect.
- **Implementation:** `corridor_frame.render_black` is used by S4, the portal hole in S3 and S5/S6.
- **Benefit:** the most visible single upgrade. The letters stand on something.

**12. The crest (12.6–13.1 s) is a single tilt over the window** ○ *(Iteration 2)*
- **Now:** the camera tilts over the top of the exit window and down onto the floor. The window is blurred heavily by the motion blur.
- **Insufficient:**
  - It is the only transition in the film that is just a camera move.
  - It is also where the motion blur smears most (n = 8).
- **Proposal:** fragment the exit window into horizontal strips as the camera crests. Each strip is time-offset, a frame echo of the rider, falling away in depth. The line passes through the gaps.
- **Implementation:** a slice of `exit_items` into N clipped PlaneImages on offset planes, each with a source-time offset, plus adaptive motion-blur samples.
- **Benefit:** a distinctive multi-stage transition that makes time displacement visible.

**13. S7 shards are thin outlines during the orbit** ○ *(Iteration 2)*
- **Now:** 1.6 px outlines plus footage flashes on half beats.
- **Insufficient:** in depth, the shards have no thickness and no shadow, so the orbit shows parallax only through position.
- **Proposal:** give the shards card thickness (Extruded, ~30 units), a contact shadow onto the far grid wall, and footage parallax inside the shard (the face rect offset by depth).
- **Benefit:** a sculptural orbit.

### MICRO

**14. Motion-blur sampling steps on the fastest moves** ○ *(Iteration 3)*
- **Now:** fixed n per time range: 4–12 samples, shutter 0.35–0.5.
- **Insufficient:** at the crest and the drop, sub-frame copies separate into visible steps at full resolution.
- **Proposal:** an adaptive sample count from the screen-space velocity of the camera target (n = clamp(v/8 px, 4, 16)).
- **Benefit:** cleaner, filmic smear without over-blurring slower frames.

**15. Captions and annotations are not on a shared typographic grid** ◐
- **Now:** mono labels at sizes 19–26, chosen per scene.
- **Insufficient:** some labels at S1 and S5 sit on unrelated baselines and sizes.
- **Proposal:** two sizes (15/20 on the page, scaled equivalents in space), three opacity steps (0.45 / 0.75 / 0.95), labels on the 96-unit page rule. Iteration 1 already uses 15/17/20 with consistent opacity steps in S1.
- **Benefit:** typographic consistency, the "finished" feeling.

**16. The red line is a flat ribbon** ○ *(Iteration 3)*
- **Now:** a 12-unit red ribbon plus one soft halo in the black worlds.
- **Insufficient:** the hero element has the least internal detail of anything on screen.
- **Proposal:**
  - a slightly lighter core;
  - a thin dark under-edge on paper (ink bleed);
  - on black, a speed-dependent halo and the glass reflection;
  - the head carries a small bright tip.
- **Benefit:** the line feels printed on paper and emissive on black, so the material character differs per world.

**17. The sound is generic synthesis with uniform space** ○ *(Iteration 3)*
- **Now:** ticks, whooshes, risers, sub hits and a synthetic engine.
  - All share one dry space, except the portal hole.
  - Impacts are single-layer.
  - There is no per-world reverb.
  - There is no doppler on the corridor passes.
- **Insufficient:**
  - The picture now has distinct materials, but the sound does not.
  - Impacts on the drop, crest and lock lack layered transients.
- **Proposal:**
  - per-world space: a dry close paper world; a long, dark reverb in the black world; a short plate in S8;
  - layered impacts (click + body + sub + tail);
  - doppler and stereo pan on the wall passes, tied to camera speed;
  - pen-on-paper friction tied to the head speed in S1;
  - silence before the lock.
- **Implementation:** `film7/sound.py` with convolution IRs generated in numpy.
- **Limitation:** checked by measurement only; I cannot listen.

**18. Grain is uniform across worlds** ○ *(Iteration 3)*
- **Now:** one luminance grain (0.02) over everything.
- **Proposal:** paper gets fibre texture (done) and less grain. Black gets finer, colour-separated grain with slight chroma at high speed, so each world has its own finish.

**19. Paper-world shadows are generic** ◐
- **Now:** one soft shadow quad per standing card.
- **Proposal:** a two-part shadow: a dark, sharp contact core near the hinge plus a soft long penumbra. Iteration 1 added the paper mount and lift shadow; the two-part shadow is next.

## Iteration 1 scope (the five weakest moments)

| # | Moment | Reel | Audit items addressed |
|---|---|---|---|
| M1 | S1 the static page | 0.0–4.6 | 1, 3, 5, 7, 8, 15 |
| M2 | S2/S3 repetitive floor, empty sky | 5.9–8.4 | 2, 3, 5, 6, 19 |
| M3 | S4 flat black corridor | 9.9–12.6 | 5, 11 |
| M4 | S5 flat THROTTLE | 12.85–15.4 | 3, 6, 9, 10, 11 |
| M5 | S8 static end card | 22.0–25.0 | 4, 5 |
