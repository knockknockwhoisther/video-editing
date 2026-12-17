# Iteration 1, sophistication: analysis and design

Iteration 1 works on the five weakest moments of `final/one_line_superbike_final.mp4` (v1), as identified in `../sophistication_audit.md`.

For each moment:
- three alternatives were developed;
- one combination was chosen and implemented in `film7/`, the Stage 7 copy of the film code;
- the result was rendered at 540×960 next to the original final.

The film's line, seams, timing and music are unchanged. Every revised segment plays at its original reel time, over the Stage 5 mix.

**How the alternatives were evaluated.** Alternatives were judged as designs and, where the decision was not obvious, with single test frames (`stills/`). Only the chosen combinations were rendered as motion. Wherever this document mentions a rejected alternative, it was never rendered as video.

---

## M1: S1 THE PAGE (0.0–4.6 s), static opening

**Weakness**
- The camera holds over one composition for four seconds.
- There is one event, the line drawing slowly, and nothing simultaneous.
- The caption says the contact patch was "tracked frame by frame", but the picture never shows it.

**Alternatives**
- **a. Instruments on the page:**
  - a loupe tracks the contact patch and magnifies it;
  - the photograph is mounted with a lift shadow;
  - the camera lands.
- **b. The page builds itself:**
  - the grid draws on;
  - type is set letter by letter;
  - rules and captions are ruled in.
- **c. Frame by frame:** on each beat a source frame is pulled out of the photograph into a contact strip, centred on the tracked point.

**Chosen: a + c, plus the letter-setting part of b**
- **Why:**
  - a and c both make the existing claim visible: tracked, frame by frame.
  - They add simultaneous events that each move at a different rate (the lagging loupe, the snapping insets).
  - The full version of b (drawing the whole grid on) was rejected. It delays the first readable frame and competes with the line, which must remain the only thing that "draws" at length.
  - Only the hero word keeps b: it is set letter by letter out of a slot on staggered springs.
- **Implemented** (`film7/page7.py`, called from `film7/paper.py`):
  - **ONE:** three glyphs rise out of a slot above the baseline on springs. Each has its own stiffness and damping: O is heavy, N medium, E light, staggered 90 ms. A baseline rule is drawn across first and then recedes. This replaces v1's tracking ease.
  - **Camera:** it lands on the page (a spring on distance, 2640 → 2400, ζ = 0.9).
  - **FIG. 1:** a hairline edge and a soft lift shadow (offset toward the light).
  - **Loupe (×2.1):**
    - The footage and the line are re-composited inside the lens: a magnified PlaneImage plus the magnified line path, both clipped to the circle.
    - The bike matte is deliberately left out of the lens, so the line reads through the tyre, like an x-ray.
    - It follows a 120 ms moving average of the head (follow-through), opens with back-out and closes with expo.
    - It carries a reading: ×2.1, CONTACT PATCH, and a live SRC time-code.
  - **Four insets:** on beats b2–b5.
    - An elbow leader is drawn from each tick under the photo to an inset (arc-length trim).
    - The inset opens downward on a spring, each a little stiffer than the last.
    - Each inset is an 84-pixel source crop centred on the tracked contact point at that beat's source time, with a crosshair, a red dot and a frame label.
    - The FIG. 1 caption moves under the inset row so the leaders never cross text.
  - **Material:** a paper-fibre ground (`comp7.PaperFloor`).

## M2: S2/S3 THE FLOOR (5.9–8.4 s), repetition and an empty sky

**Weakness**
- Eight identical cards stand with one curve.
- The top 40% of the frame is blank paper.
- The grid is painted over the cards: a v1 layer-order defect.

**Alternatives**
- **a. Physicality:**
  - every card on its own spring (overshoot past vertical, settle);
  - a paper mount;
  - correct floor ordering.
- **b. The sky is used:** a hairline rises from each card to a callout (FIG. n / SRC / 0.90×) that rises and overshoots with the card.
- **c. The floor is drafted:** dashed echo rules shadow the red line at ±96 and +180, drawn 0.22 s behind the head.

**Chosen: a + b + c** (they are layers of one system, not competing options).
- A fourth option was rejected: large out-of-focus type in the sky. It needs a depth-of-field pass that the engine does not have yet. It is planned for Iteration 2 with a proper defocus pass.

**Implemented**
- `page7.fig_theta`, `mount`, `callout_items`, `echo_items`.
- `page7.floorize`: floor paths sort as ground but fog at their real depth. This fixes the grid-over-cards defect.

## M3: S4 THE CORRIDOR (9.9–12.6 s), flat black

**Weakness**
- Footage panels float on flat black.
- Nothing connects the walls to the ground.
- The space reads as a dark diagram.

**Alternatives**
- **a. Glass floor:** a planar reflection of walls, window and line, blurred, with falloff.
- **b. Light:** each panel emits light, with a light pool on the floor under each wall panel and a gradient haze toward the vanishing point.
- **c. Panel variation:** panels of different heights and depths, some lifted off the floor and some leaning, with thickness.

**Chosen: a**
- It is the single change with the highest return.
- It is physically consistent, because the reflection contains exactly what is there.
- The same pass serves the portal hole (S3) and the type world (S5/S6), so the black world gets one consistent material.
- b and c are kept for Iteration 2. b risks greying the black; c changes the corridor's matched geometry at the S4→S5 seam and needs care.

**Implemented**
- `comp7.mirror_items` / `glass_floor` / `render_over`.
- `corridor_frame.render_black(strength 0.30)` is used in S3's portal hole, S4, and S5/S6 (strength 0.34).

## M4: S5 THROTTLE (12.85–15.4 s), a flat word

**Weakness**
- 13.0–14.2 s shows a flat paper word on black from above, and nothing builds.
- The letters then hinge up with eight identical curves.
- The grid is painted over the flat letters: the same v1 ordering defect as M2.

**Alternatives**
- **a. Drafted:** outlines stroke on letter by letter, then a fill sweeps across.
- **b. Plan:** the type's construction (baseline, cap line, underline rule, advances) is ruled on the floor. The footprints stay after the letters stand.
- **c. Extruded rise:** the letters are pushed up out of the floor with growing depth, instead of hinging.

**Chosen: a + b, with spring hinges**
- a and b together show "typography as architecture" literally: a plan, then a building.
- c was rejected because it would replace the hinge motion. The hinge belongs to the film's grammar: the same motion appears with the paper figures and the LINE plane.
- Springs replace the expo hinge, one per letter: the T and O are heavy and damped; L and E are light and overshoot.

**Implemented** in `film7/typeworld.py`:
- `plan_items`, `flat_letter_items`, footprints;
- `T_SPRING`;
- grid floorized;
- glass floor (the standing extruded letters reflect).

## M5: S8 THE LOCK (22.0–25.0 s), a static end card

**Weakness**
- After the lock the frame is completely still for 2.6 s.
- The film about motion ends on its stillest frame.

**Alternatives**
- **a. Camera continues:** a slow push toward the plate, with the far grid wall parallaxing.
- **b. Mounted as the last figure:** crop marks drawn corner by corner, registration targets and FIG. 11, bookending FIG. 1 on the page.
- **c. The line continues:** in the last second the hairline under the mark runs on out of frame.

**Chosen: a + b + c** (they are compatible and each is restrained).
- A fourth idea, a slow return of the footage behind the plate, was rejected. It would compete with the logo, which the brief keeps unaltered.

**Implemented** in `film7/mark.py`:
- `camera()`: push of 5%;
- `plate_items()`;
- hairline extension (expo-in over the last 0.85 s);
- paper material on the far plane at 40%.

## Shared code (new, reusable)

`stage7/lib7/comp7.py` contains:
- compositing passes: `render_rgba`, `render_over`, `over`;
- planar reflection: `mirror_items`, `glass_floor`;
- paper material: `paper_tile`, `PaperFloor`;
- motion: `spring`, `back_out`;
- path trimming: `trim`, which handles multi-contour paths; a bug where only the last contour survived was found and fixed during this iteration.

The engine (`_lib/ol.py`) and the Stage 5 film code (`film/`) are untouched.

## Sound

The sound is unchanged in Iteration 1: the segments play over the Stage 5 mix. The sound program (per-world space, layered impacts, doppler, pen friction) is scheduled for Iteration 3. I cannot listen to audio, so any sound work will be verified by measurement only.
