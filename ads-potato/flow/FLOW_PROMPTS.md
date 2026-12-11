# Google Flow (Veo) prompts — Ads Potato · Case Files #01

## How to use this in Flow

1. Make a new project and set the aspect ratio to **9:16 (portrait)**.
2. Choose **Frames to Video**. Upload the **START** frame and, where one is given, the **END** frame from `01_keyframes_fullres/`. Then paste the prompt for that shot.
   - Using both a start and an end frame keeps Potato looking the same from shot to shot.
   - With only a start frame, Veo tends to change the character.
3. Each Flow clip is about 8 s. Many shots here are shorter: generate the clip, then trim it to the shot length in the table in `SCRIPT.md`.
4. **Sound:**
   - Veo 3 adds its own audio. Mute it in your edit and use the files in `03_voiceover/`, `05_sfx/` and `06_music/`.
   - Each prompt ends with "no dialogue, no music" so the clip comes out cleaner.
5. **Text:** Veo often garbles text.
   - If a word comes out wrong, generate the shot without text.
   - Then add the title or label in your editor using the fonts in `07_assets/fonts/`: Luckiest Guy for the titles, Gochi Hand for "people", Special Elite for the clippings and chart labels.
6. **The TV screen:**
   - The TV keyframes show a **dark navy placeholder card** ("… CLIP · drop real clip here"). Keep that placeholder in Flow.
   - In the edit, put the real ad footage over the screen with corner pinning, at the times listed in `SCRIPT.md`.
   - Don't ask Veo to make Coca-Cola or Cadbury logos, ads or any real person. Use the real footage, with the credit line under it.
7. Generate 2–4 versions of each shot and keep the one where Potato's face matches the keyframe best.

---

## STYLE BLOCK (paste at the start of every prompt)

> Hand-sketched 3D cartoon animation, toon shading with three flat tones, wobbly dark-brown ink outlines (#3A2A1F) that gently boil and shimmer, soft cross-hatching in the shadows, visible warm paper-grain texture, full colour with a warm palette of peach #F6D9B8, sky blue #9ED3F0, butter yellow #F5C04A and coral red #F05A4F accents. Cosy, handmade, storybook feel. Smooth cinematic motion, gentle slow camera movement, shallow depth of field, soft warm sunlight from a window on the left. Vertical 9:16.

## CHARACTER BLOCK (paste whenever Potato is in the shot)

> The hero is "Potato": a small, lumpy, golden-brown potato character with speckled skin, two bright green leaves sprouting from the top of his head, big glossy black cartoon eyes with white highlights, thin expressive dark eyebrows, round pink blush cheeks and a small expressive mouth. In some shots he has short stubby potato-skin arms with round hands. Keep his face, proportions and colours exactly the same as in the reference frame.

## NEGATIVE / ENDING (paste at the end of every prompt)

> Keep the same character design and art style as the reference frames. No photorealism, no extra characters, no brand logos, no real people, no new text. No dialogue, no music, no subtitles.

---

## PART 1 — The hook (0–10.5 s)

### Shot 1 · 0.0–3.0 s · `p1_shot1_START.png` → `p1_shot1_END.png`
> [STYLE] [CHARACTER] A sunny cartoon kitchen with a peach tiled wall, a window with blue sky and a fluffy cloud, and a shelf of coloured jars. Two chunky cartoon hands enter the frame: the left hand in a blue sleeve gently tosses Potato up into the air, and the right hand holds a large shiny chef's knife upright. Potato rises in a soft arc with his eyes peacefully closed and a calm little smile. Slow dolly-in toward Potato. [NEGATIVE]

### Shot 2 · 3.0–4.5 s · `p1_shot2_START.png` → `p1_shot2_END.png`
> [STYLE] [CHARACTER] Dramatic slow motion. Potato tumbles and spins slowly in mid-air in the kitchen, eyes still closed and sleepy. The blade of a big chef's knife sweeps in from the right toward him in a smooth arc, glinting in the sunlight. The camera slowly orbits around Potato. Tense, cinematic, almost frozen time. [NEGATIVE]

### Shot 3 · 4.5–5.0 s · `p1_shot3_START.png` → `p1_shot3_END.png`
> [STYLE] [CHARACTER] Sudden freeze-frame. The knife blade stops just a couple of centimetres from Potato. His eyes SNAP wide open in shock, his mouth opens into a small "o", and three short black comic shock lines pop out above his head. A tiny camera punch-in with a hard stop. Everything else stays perfectly still. [NEGATIVE]

### Shot 4 · 5.0–8.0 s · `p1_shot4_START.png` → `p1_shot4_END.png` · TALKING
> [STYLE] [CHARACTER] Close-up of Potato floating in front of the kitchen window, looking straight into the camera and talking with expressive mouth movements, eyebrows raising in disbelief, a slight head tilt and one blink. The hand-drawn red word "EMPTY?" pops in with a bounce on the left, and an empty red outline heart pops in on the right. A slow, gentle push-in. [NEGATIVE]
> *Lip-sync to the voice line "Wait! Why do AI ads feel so empty?" (5.05–8.15 s). If the mouth doesn't match, keep the shot and nudge the voice by a few frames.*

### Shot 5 · 8.0–10.5 s · `p1_shot5_START.png` → `p1_shot5_END.png` · TITLE CARD
> [STYLE] [CHARACTER] Title card moment. Chunky red hand-lettered "ADS POTATO" drops in from the top with a squash-and-stretch bounce, and a butter-yellow paper banner reading "CASE FILES #01" slides in under it with a red hand-drawn circle around "#01". Potato drops down and lands on a wooden chopping board with a squishy squash, then two short stubby arms pop out of his sides and he gives a proud little "ta-da" pose. A slow pull-back. [NEGATIVE]
> *Tip: generate this shot without the text, then add "ADS POTATO" (Luckiest Guy, coral) and "CASE FILES #01" in the edit. It will look much cleaner.*

---

## PART 2 — The Coke AI story (10.5–21 s)

### Shot 2a · 10.5–17.6 s · `p2_shot2a_START.png` → `p2_shot2a_END.png`
> [STYLE] [CHARACTER] Potato sits on a wooden table in the kitchen next to a chunky orange retro CRT television with two antennas with red tips. A small white card reading "2024" sits on top of the TV. The TV screen shows a static dark navy placeholder card with a small play icon; it stays completely unchanged and still. Potato watches the TV, then looks back at the camera, unimpressed, with his eyebrows lowering. One by one, three torn paper clippings with tape slap onto the wall behind with a little bounce: "creepy", "fake", "soulless", in typewriter font. A slow sideways camera drift. [NEGATIVE]
> *In the edit, put the Coke 2024 AI ad footage on the screen from 10.5 to 17.6 s.*

### Shot 2b · 17.6–21.0 s · `p2_shot2b_START.png` → `p2_shot2b_END.png`
> [STYLE] [CHARACTER] Close on Potato and the orange retro TV. The card on top of the TV flips over like a calendar page from "2024" to "2025". Potato looks at the screen, then turns to the camera, lifts his little arms and does a big tired shrug with half-closed eyes and a flat mouth: "meh". The TV screen keeps showing the same static dark navy placeholder card, unchanged. Gentle push-in. [NEGATIVE]
> *In the edit, put the Coke 2025 AI ad on the screen from 17.6 to 21.0 s.*

---

## PART 3 — Why it matters (21–31.5 s)

### Shot 3a · 21.0–24.1 s · `p3_shot3a_START.png` → `p3_shot3a_END.png`
> [STYLE] [CHARACTER] A cream paper chart board pinned to the kitchen wall with a red pin, titled "MEMORY SIGNAL". A tall, lively coral-red wavy line labelled "real ads" draws itself across the board as if sketched by an invisible marker, then a flat, weak grey line labelled "AI ads" draws underneath. Potato stands in front of the board and points at it with one stubby arm, nodding. Slow camera move to the right. [NEGATIVE]

### Shot 3b · 24.1–27.1 s · `p3_shot3b_START.png` → `p3_shot3b_END.png`
> [STYLE] [CHARACTER] Potato holds up a wooden picture frame with a warm sepia sketch of a happy family sitting at a dinner table. The frame starts to glow with a soft golden light, and the whole scene turns warmer: golden hour light washes over Potato, with soft glowing dust motes. Potato's eyes soften and he smiles warmly. Slow, emotional push-in. [NEGATIVE]

### Shot 3c · 27.1–31.5 s · `p3_shot3c_START.png` → `p3_shot3c_END.png`
> [STYLE] [CHARACTER] Potato sits next to the orange retro CRT TV; the screen shows a static dark navy placeholder card that stays unchanged. A big red oval rubber stamp reading "NO AI" slams onto the front of the TV screen with a hard impact, a little camera shake and a puff of dust. Potato blinks, impressed, then gives a small approving nod. [NEGATIVE]
> *In the edit, put the Coke 2026 live-action ad on the screen from 27.1 to 31.5 s. Keep the stamp on top of the footage. The best way is to add the "NO AI" stamp yourself in the edit.*

---

## PART 4 — The twist and the question (31.5–42 s)

### Shot 4a · 31.5–33.8 s · `p4_shot4a_START.png` → `p4_shot4a_END.png`
> [STYLE] [CHARACTER] A big butter-yellow map of India (official outline, the same as the reference frame) floats on a soft sky-blue wall. Hundreds of tiny warm shop lights twinkle on across the map one by one, spreading from city to city like fireflies, until the whole map glows. Potato sits below on a wooden floor, looking up in wonder with wide sparkling eyes and his arms out. A slow tilt up. [NEGATIVE]
> *Keep the map outline from the reference frame. Don't let Veo redraw it.*

### Shot 4b · 33.8–37.0 s · `p4_shot4b_START.png` → `p4_shot4b_END.png`
> [STYLE] [CHARACTER] Potato sits next to the orange retro TV (its screen shows a static dark navy placeholder card that stays unchanged). On the left, a red outline heart fills up from bottom to top with glossy coral-red, like liquid rising. A small golden trophy with a star pops up next to Potato with a sparkle and a little shine. Potato looks delighted and bounces happily. Gentle push-in. [NEGATIVE]
> *In the edit, put the Cadbury clip on the screen from 33.8 to 37.0 s, with the credit "Ad: Cadbury / Ogilvy". Don't show any real person's likeness in the generated part.*

### Shot 4c · 37.0–39.5 s · `p4_shot4c_START.png` → `p4_shot4c_END.png`
> [STYLE] [CHARACTER] Split-screen composition: the left half is cool grey and slightly desaturated, the right half is warm butter-yellow. Potato sits exactly on the dividing line, looking left at an empty grey outline heart (sad), then right at a full glossy red heart (happy), and his expression changes from disappointed to warm. The hearts gently pulse. A slow, steady push-in. [NEGATIVE]
> *Add the text in the edit: "COKE: REPLACED people" on the left and "CADBURY: HELPED people" on the right.*

### Shot 4d · 39.5–41.6 s · `p4_shot4d_START.png` → `p4_shot4d_END.png`
> [STYLE] [CHARACTER] Same split screen. The hearts shrink away, and two chunky 3D buttons pop up with a bounce: a grey one on the left and a coral-red one on the right. Potato looks straight into the camera, raises an eyebrow and gives a big playful WINK with a cheeky smile, as if asking the viewer to pick. [NEGATIVE]
> *Add "COKE" and "CADBURY" on the buttons in the edit.*

### Shot 4e · 41.6–42.0 s · `p4_shot4e_END.png` (still image)
> No video needed: hold this still of the empty red outline heart on cream paper for 0.4 s. It loops back to the start.

---

## Extra: one-shot "character sheet" prompt (to lock Potato's look)

If Flow lets you add an ingredient or reference image, upload `01_keyframes_fullres/p1_shot4_START.png` (the clearest close-up of his face) as the character reference, with this prompt:

> [STYLE] Character turnaround of "Potato": a small lumpy golden-brown speckled potato with two green leaves on top, big glossy black cartoon eyes, thin dark brows, pink blush cheeks, small mouth, short stubby arms. Front, three-quarter and side views on cream paper, the same toon shading and sketchy brown ink outlines.

## Editing order after Flow
1. Lay the Flow clips on a 9:16 timeline at 30 fps, trimmed to the shot times in `SCRIPT.md`.
2. Put the real ad footage on the TV screens with corner pinning, and add the credit lines.
3. Add the voiceover: `03_voiceover/vo_full.wav`, or the four part files at 0, 10.5, 21 and 31.5 s.
4. Add the sound effects from `05_sfx/` using `sfx_cue_sheet.csv`. Add the music bed at -24 dB under the voice.
5. Add the captions: import `04_captions/ads_potato.srt`, or copy the style from `captions.ass`. Keep them at about 74% height and out of the bottom 20%.
