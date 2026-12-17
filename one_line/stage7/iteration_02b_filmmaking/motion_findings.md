# Film-wide motion review (Iteration 2B)

**Data:** `motion_curves.csv`. **Chart:** `comparison_frames/motion_curves.png`.

**Method:** 100 samples, one every 0.25 s from reel 0.05 to 24.80. Each sample is a pair of frames, t and t + 1/30, rendered from the current film7 code at quarter scale. The pair is measured with dense optical flow (Farneback) and reported in px/frame at 1080 wide, as the median and 90th percentile (p90). No film render was needed.

**Measurement caveat:** the grey v1 curve comes from decoding pairs out of the final mp4. About half of those pairs decoded as identical frames, which gives the zig-zag to zero. Only v1's *peaks* are meaningful. The red 2B curve is reliable.

## Energy profile (2B, p90)

| Section | Mean | Peak | Notes |
|---|---|---|---|
| S1 page (0–4.88) | 19 | 154 | The peak sits at the drop: the whip off the page at 4.55–5.05 |
| S2–3 fold / chase | 44 | 145 | Dive at 7.0–7.6 (92 → 110); the TIME-RELIEF-style hang at 5.3–6.7 dips to 8–30 |
| S4 corridor | 44 | 105 | Peak at 10.8; the TIME RELIEF hold is visible as a dip around 12.8–13.1 |
| S5 type | 31 | 51 | Steady |
| S6 | 37 | 105 | Peak at the S5\|6 seam (17.3) |
| S7 | 21 | 73 | v1: mean 43, peak 207. The cuts happen under a nearly still camera; the release peaks at 20.8 |
| S8 | 0.3 | 0.7 | **Effectively a still frame for 3 s** |

## Findings

1. **The film's most violent motion is its first transition.** The page-to-world whip at the drop (≈ 150 px/frame) is faster than the dive, the corridor or any seam later in the film. It is inherited from v1, whose peak is in the same place, and was not changed in 2B. The energy arc therefore starts at its maximum and never exceeds it. *Recommendation:* bring the drop whip down to about 100 so that the dive (7.5) and the corridor rush (10.8) become the peaks, giving the film a build.

2. **7 → 13 s barely breathes.** Between the dive and the crest, p90 rarely drops below 15. The only real rests are the fold hang (5.3–6.7) and the TIME RELIEF hold (12.8–13.1). The new hold registers in the curve, but it is short. *Recommendation:* consider a second deliberate deceleration at the portal approach (9.0–9.5).

3. **The seams are smooth.**
   - S6\|7 rises from 4 to 33 with the first cuts: no jump. The arriving line *is* the cut.
   - S4\|5 shows no spike.
   - The portal (9.55) peaks at 68, then settles to 41.
   - The S5\|6 seam (17.3, 105) is the largest seam spike. It is a whip in both v1 and 2B. It is consistent with the drop, but it is the last big whip, and it competes with the S7 release.

4. **S7 is now the calmest action section** (mean 21, against v1's 43). The cuts are the action and the camera watches. The release at 20.8 (73) is the only motion peak in S7. This is intentional, and I think correct.

5. **S8 is static.** The "slow push" after the lock (5 %) measures under 1 px/frame, which is imperceptible. *Recommendation:* either commit to a held end frame, or make the push read at about 3–5 px/frame.

6. **The opening** has a small settle at 0.3 s (42), then about 4 s of near-stillness on the page. This is by design (the page read), and is unchanged since Iteration 1.

## Not acted on in 2B

Findings 1, 2 and 5 change timing that the mix is built on. I am flagging them rather than changing them before you have reviewed this iteration, because I cannot hear how they land against the music.
