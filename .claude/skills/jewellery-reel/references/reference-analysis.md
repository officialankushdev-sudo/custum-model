# Reference video analysis

Source: 1080x1920, 23.976 fps, 320 frames, 13.35 s. Sampled at 22 fps (294 frames, numbered 0 to 293) and measured at the full frame rate. The style is a phone-shot jewellery reel with no captions, logo or voice-over; the audio is a sung track with a strong beat.

## Shot list

| Shot | 22 fps frames | Native frames | Time (s) | What happens | Measured movement |
|---|---|---|---|---|---|
| S01 | 0-27 | 0-30 | 0.00-1.29 | Front view, both hands adjust the choker, smile to camera | Almost none (zoom +1%) |
| S02 | 28-46 | 31-50 | 1.29-2.13 | Macro of the centre stone on black velvet, five pearl drops in view | Slides left 9% of width |
| S03 | 47-71 | 51-77 | 2.13-3.25 | Head turned left, eyes down, hands slide outward from the choker | Zoom +2% |
| S04 | 72-87 | 78-95 | 3.25-4.00 | Side of face, earring close-up, hand leaves frame right, hair falls | Drifts left 12% |
| S05 | 88-113 | 96-123 | 4.00-5.17 | Extreme macro of the stud on black, turning; white reflection crosses the stone | Turns, left edge to side view |
| S06 | 114-135 | 124-147 | 5.17-6.17 | Three-quarter side view, hair tucked, eyes close then open, looks away | Zoom +13%, including body movement |
| S07 | 136-149 | 148-163 | 6.17-6.84 | Full set on a black bust, leaves behind | Zoom -4% |
| S08 | 150-181 | 164-197 | 6.84-8.26 | Wide view, turns to show the back of the saree, eyes on camera, smile | Zoom -5% |
| S09 | 182-199 | 198-216 | 8.26-9.05 | Lips to chest, choker fills the width | Almost none |
| S10 | 200-234 | 217-255 | 9.05-10.68 | Hair flick, turn to camera, laugh, hand to chest | Camera arcs around the model |
| S11 | 235-252 | 256-275 | 10.68-11.51 | Closer view of studs and choker on the bust | Small arc, zoom -2% |
| S12 | 253-273 | 276-298 | 11.51-12.47 | Earring close-up, eyes close, rainbow flare top left | Zoom +7% |
| S13 | 274-293 | 299-319 | 12.47-13.35 | Full set, wider, bottom third empty | Zoom +7% |

Movement was estimated by tracking points between frames. In worn shots it mixes camera and body movement, so `still` values in the template are gentler wherever a flat image cannot copy the real movement (S04, S05, S06, S10, S11, S12).

## Editing pattern

- Average shot length is 1.03 s; the shortest is 0.67 s (S07) and the longest 1.63 s (S10).
- Every join is a hard cut except S09 to S10: a 12-frame cross-dissolve over native frames 211 to 222.
- Worn and product shots mostly alternate. No two product shots sit side by side, so each macro answers the worn shot before it.
- Shot size changes at every cut. That contrast is what makes the short cuts readable.
- The three full-set views (S07, S11, S13) use different distances.
- The end frame leaves its bottom third empty, so a caption or button can sit there.

## Light and colour

Product shots are dark (average brightness 43 to 61 out of 255) and worn shots are brighter (82 to 121). Skin and gold are warm, surroundings are charcoal and black, and the green of the stone repeats in the outfit and plants. The build script nudges each shot towards its original brightness by a limited amount, so product colour stays true.

## Sound

The beat is roughly 108 BPM (it can also be counted at 72). Loudness is -9.4 LUFS with peaks slightly above 0 dB, which is too hot, so the skill targets -14 LUFS instead. The song is not included.

## Inconsistencies in the reference to avoid

These are the errors the `lock` text and the contact-sheet check exist to prevent:

- The centre stone is square in S02 and looks like a cut-corner octagon in S05 and S11.
- The surrounding stones are leaf-shaped in S02 and pear or triangle-shaped in S05.
- S11 shows a pearl chain at the top of the choker; the other shots show gold.
- The earrings have hanging jhumka drops when worn, but are plain studs on the display.
- The bindi appears only in S06.
- Skin and lip colour are noticeably more saturated in S09 and S10.
