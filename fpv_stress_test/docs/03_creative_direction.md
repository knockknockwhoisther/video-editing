# Creative direction — ज़िंदगी / ZINDAGI: a choreography for machines, water and air

## Thesis
The song's title says it: *my life is dance, dance*. This film refuses to treat the footage as motorsport. It treats it as **choreography**.

An F1 car does a doughnut: that is a pirouette. A wakeboarder carves a spray fan: that is a port de bras. The drone circles the car the way a partner circles a dancer. The spiral ramp, the stadium yard lines and the parking-lot grid are floors marked for steps. Miami is the stage.

So the film borrows the visual language of **dance notation**: choreographers' floor diagrams, counted steps, dotted paths with arrowheads and numbered positions. That language is drawn onto the real footage, following the real motion. It is a score being written by machines as they move.

The song gives the structure. It is the only place in this track where the music itself counts in: a break of stabs and then four even hits, *five, six, seven, eight*, before the drop. The film opens in that count-in, frozen. Each count is a held position. On "one", everything is released.

Structure: **stillness → count-in → release → duet → floor → the city as the final stage.**

## Visual language
- **Positions and phrases.** Shots are grouped in 8-beat phrases. Each phrase is one dance idea: the partner, the pirouette, the duet, the floor, the stage.
- **Notation drawn on footage.** Hairline paths, beat dots, arrowheads and small numbered labels. They are tracked to real motion (car, wheel, rider), so the graphics follow the movement instead of decorating it. They appear rarely, only where the motion is itself the choreography.
- **Paper.** Graphic moments live on a warm paper ground (#ECE6DA). Live action is cut into it through editorial windows, like pages of a choreographer's notebook. It is used three times: opening, duet and end card. It is not a constant frame.

## Colour treatment: "paper, ink, vermilion"
- Highlights roll off softly into a warm paper white instead of clipping to digital white. Smoke, spray and dust become cream, so they act as the "paper" inside the footage.
- Shadows go to a neutral-cool ink (around #14161E). They are not teal.
- Greens are pulled down and toward olive/ochre (the marsh and grass are drab in the source). Skies go toward a pale powder blue. Overall saturation is restrained.
- One accent, **vermilion** (#E0452B). It is the car's own red, so it is shared by the livery, the notation lines and the numerals.
- Texture: subtle halation on hot highlights, fine luminance grain at 4K, gentle vignette. Sharpening is restrained (the AV1 source has compression texture; oversharpening exposes it).

## Typography
- **Instrument Serif** (regular and italic): an editorial, fashion-campaign display serif for titles and captions.
- **Tiro Devanagari Hindi**: the Hindi title ज़िंदगी and the count-in numerals ५ ६ ७ ८, paired with the Latin serif. The song is Hindi, so the film speaks both scripts. Nothing is translated literally: the Hindi is the display voice and the Latin is the caption.
- **DM Mono**: small annotations (beat counts, positions, coordinates of a step).
- No racing fonts, no speedometers, no HUD.

## Graphic system
Registration crosses, dotted paths with beat dots, arrowheads, numbered position circles, a single hairline "floor line", and editorial windows with thin rules and captions. Line weight is constant (about 0.08 % of frame width) and so is the colour set (paper, ink, vermilion).

## Transition language
Transitions are motivated by the footage, never stock:
1. **Freeze → release** (positions held on the count, released on the drop).
2. **Circle match** (doughnut arc → spiral ramp rings, rotation and scale aligned).
3. **White → white** (wake spray white-out into dust white-out, carried by a displacement dissolve).
4. **Whip continuity** (the source's own whip-blurs, re-timed so the cut lands inside the blur).
5. **Notation carry-over** (a drawn path in one shot continues into the next shot's motion).

## Camera and motion treatment
No fake handheld and no fake shakes; the FPV motion is the camera. Re-timing is the tool: speed ramps that **decelerate into** a pose and **accelerate out** of it, frame-blended motion blur on speed-ups, and optical-flow interpolation on slow-downs. Freezes get a slow 2.5D push (subject isolated from the background, parallax between layers) so a held frame still breathes.

## Editing rhythm
- Count-in: cuts on every hit (music-driven).
- Hook (4 phrases): cuts mostly on beats and half-bars, with ramps peaking on downbeats.
- Some cuts are deliberately **off the beat**, where the motion is the rhythm (whips, the spiral's rotation).
- Groove: longer takes. The floor and the city get room.
- Ending: the music stops on a downbeat, and the image holds in silence for a breath before the title.

## Sound philosophy
The song leads. Sound design adds **physicality and the hand of the choreographer**:
- Source engine audio, high-passed under 180 Hz so it does not fight the song's bass, is used on the passes where the image demands it.
- Air: a designed wind bed driven by the measured optical-flow speed of each shot, so it is faster when the image moves faster.
- Water: filtered noise granules shaped to the spray.
- Tyre: resonant filtered noise on the doughnut.
- **Pencil-on-paper** strokes when notation draws. This is the film's signature sound, and the only "graphic" sound.
- Low body impacts only on the release (drop) and the final stop. No whoosh on every cut.
