# Vertical, VFX-heavy: five creative directions (v2)

Replaces the 16:9 directions in `creative_directions.md`, which are kept for reference.
**Format for all five:** 9:16, 1080×1920, cut from a full-resolution 1215×2160 slice of the 4K source. About 30 s.

**Proof frames:** `vfx_tests/V1..V5_*.png`, also tiled in `vfx_tests/vertical_vfx_board.jpg`.
They're **real renders** from the 4K source frames using the tools listed at the end: the car was cut out by a model,
frames were aligned with SIFT tracking, and the warps and light passes are computed. But they're **stills**.
Nothing has been animated yet. I judge them from the frames only; I can't watch video or hear audio.

**Music, either window:**
- **A.** 4:57.0 → 5:27.0. A half-time build, then the full groove drops at **5:11.36**, about 14.4 s into the edit.
- **B.** 3:06.83 → 3:36.8. The kick is in on frame 1, straight after the song's 8.5 s break. Best for a hook-first Reel.

---

## V1 · GHOST RUN: clone trails
**Signature effect:** the car is cut out and tracked to the road. On each beat it leaves a ghost clone behind,
so the tarmac fills with a line of #33s, like a choreographed dance line. On the drop, the clones snap into a formation.
- **Proof:** `V1_clone_trail.png`. The drift at 44.5–46 s, with SIFT background tracking chained frame to frame,
  and 7 future positions stamped as magenta-fading ghosts.
- **Also:** a time-echo smear on the donuts, freeze-and-clone on the water-skier, and speed ramps with frame blending.
- **Works best on:** top-down and chase shots (39–47 s, 2–3 s). Close-ups don't segment cleanly.

## V2 · DISCO MIAMI: colour isolation and light
**Signature effect:** during the build, the world drains to a Miami teal duotone and only the subject (car or skier)
keeps its colour. Light rays burst from behind it and star glints flash on the beat. On the drop, full colour comes back in one frame.
- **Proof:** `V2_disco_isolation.png`. The skier is cut out and kept in colour, the world is duotone,
  with radial light rays from the subject, bloom and glints.
- **Also:** strobe flashes on bars, mirror-ball sparkle particles, and halation on highlights.
  This is the closest to the song's 1989 disco feel.

## V3 · MIRROR WORLD: kaleidoscope
**Signature effect:** the frame folds into a spinning 8-way mirror on the beat. The car-park helix becomes a mandala,
the stadium folds into a teal flower, and the closing skyline becomes a city kaleidoscope.
- **Proof:** `V3_kaleido_spiral.png`. The helix at 13 s, folded 8 ways with a twist, bloom and vignette.
- **Also:** the mirror fades in and out by bar, mirrored splits on chase shots, and a rotation lock to the beat.
- **Risk:** it's the most abstract. It works best as one 4–6 s section inside another direction.

## V4 · PANEL BREAK: split-screen stack
**Signature effect:** the vertical frame holds 3 moments at once (smoke, drift, water), like a Bollywood split screen.
On the drop, the car **leaves its panel** and drives over the borders. Then the panels shatter into one full-frame shot.
- **Proof:** `V4_stack_breakout.png`. Three 16:9 panels with the drift car cut out, scaled up, given a shadow,
  and overlapping the panel above.
- **Also:** panels slide on the beat, the next shot is revealed through a panel, and the panels count the beat (1–2–3).

## V5 · WORLD TYPE: lettering placed in the scene
**Signature effect:** the title is placed into the world as giant road paint, one word per location.
**ZINDAGI** on the causeway, **MERI** on the stadium pitch, **DANCE** on the tarmac, **DANCE** on the water.
The camera moves through the words and the car drives over them.
- **Proof:** `V5_world_type.png`. "DANCE" is laid in perspective on the tarmac, picks up the road's shading
  and wear, and the cut-out car sits on top.
- **Honest note:** in the proof, the road plane is placed by hand for one frame. In the edit, each word would be
  tracked across its shot with the same SIFT tracking used in V1.

---

## Recommendation
Build **one lead direction with one or two supporting effects**, not all five. My pick for a 30 s Reel:
**V2 DISCO MIAMI as the lead** (build in duotone, drop into full colour), **V1 ghost clones** on the top-down drift,
and **V5 world type** for the title on the tarmac.

## What I can and can't do here
**Can (code: OpenCV, rembg, numpy, ffmpeg):**
- cutting out the subject (rotoscoping)
- 2D and planar tracking, clones
- speed ramps with frame blending
- colour isolation, light rays, bloom, glints, particles
- kaleidoscope and mirror effects, split screens
- glitch and VHS effects
- kinetic and tracked typography

**Can't here:**
- true 3D camera solving or a 3D engine
- generating new photoreal shots (AI video tools cost credits, so I'd ask first)
- clean cut-outs on extreme close-ups of the car (it only picks the wheel), which would need a colour-key fallback
