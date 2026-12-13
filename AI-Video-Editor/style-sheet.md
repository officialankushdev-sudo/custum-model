# Style sheet — "Old-money cinematic + glass SaaS" (v1, DRAFT: awaiting user approval)

Source: user's brief (cream / brown / coffee, cinematic, old money, punchy accent, premium glass UI) and the
MotionCue flat-motion reference screenshot. The YouTube reference (ZK-rNEhJIDs) could not be downloaded
(bot check); update this file once the user supplies the file.

## Canvas
- 1080x1920, 30 fps, vertical. Source footage re-encoded with `-g 15` (keyframe every 0.5 s).

## Colour
| Role | Hex |
|---|---|
| Cream (text) | #F4EBDD |
| Ivory (highlights) | #FBF6EC |
| Espresso (ground) | #1E120C |
| Coffee (glass base) | #3A2216 / rgba(46,27,17,.58) |
| Mocha | #5A3A28 |
| Caramel | #B07B4F |
| Ember (punch accent, 1 word per caption) | #FF5B1F |
| Brass (kickers, rings, hairlines) | #E0B15A |

## Footage grade (via `hyperframes media-treatment`, never CSS filters)
`{"preset":"warm-daylight","intensity":0.8,"adjust":{"contrast":0.1,"saturation":-0.06},"details":{"vignette":0.28,"grain":0.12}}`
Plus a bottom scrim: linear-gradient(180deg, rgba(30,18,12,0) 0%, .5 at 42%, .82 at 100%), 820 px tall.

## Type
- Hero words: Playfair Display 900, UPPERCASE, cream, -0.01em tracking, 108-150 px (first caption biggest).
- Emphasis line: Playfair Display 900 italic, ember, 62-100 px.
- Kickers: Montserrat 800, 40 px, +0.28em tracking, brass, UPPERCASE.
- Max 2-3 words per caption group, one ember word per group.

## Glass panel
- Position 96,1352, 888x336, radius 44, blur 26 px, saturate 1.35, coffee tint rgba(46,27,17,.58)
  over a cream->caramel diagonal gradient, 1.5 px border rgba(251,246,236,.38), inner top highlight,
  shadow 0 36 90 rgba(20,10,5,.55). A diagonal light sweep crosses the panel on each caption change.
- Never over the face; panel sits on the chest zone below the chin.

## Graphics
- 1.5 px cream hairline frame inset 40 px (opacity .5).
- Ember orb (150 px) behind the glass, brass ring (260 px, 8 px stroke) peeking at the corner, ember ring burst on the payoff.
- Shapes only move on a caption change (carry), never idle loops.

## Motion
- Panel in: 0.6 s expo.out, blur 10 -> 0, y +56 -> 0. Exit 0.2 s power3.in.
- Captions: blur-in 0.13-0.2 s power4.out; letters staggered 0.03-0.04 s; exits 0.12 s.
- Punch-ins: +3.5-6% scale on emphasis words, 0.45-0.5 s power2.inOut, then back.
- A change roughly every 1.2-1.5 s. Hook = the first caption (0.12 s), biggest on screen.

## Sound
- Voice stays the loudest (source mean -11.8 dB). SFX at 0.3-0.5 gain, music bed ~0.14 gain under voice.
- Cues: whoosh on panel in, pop on first hero, soft click on "technology", sparkle on the ember word,
  cinematic whoosh then bass hit on the payoff. Two or three variants of repeated sounds.
- Bundled Pixabay-licensed SFX only (see assets/sfx/CREDITS.md). No copyrighted reference audio.

## Safe zone
- Text sits at y 1352-1688 because the speaker's face fills y 40-1320. `check` warns `outside_safe_zone`
  for TikTok/Reels/Shorts bottom UI; accepted deliberately for this tight selfie framing unless the user asks otherwise.
