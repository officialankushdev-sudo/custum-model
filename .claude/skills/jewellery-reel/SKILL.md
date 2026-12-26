---
name: jewellery-reel
description: Turn a product photo and a storyboard into the same fixed-format 13-shot vertical product reel every time (13.35 s, 1080x1920, no text), alternating worn shots with product macros. Produces 13 image prompts, 13 motion prompts, an assembled MP4, a contact sheet and a quality report. Use whenever the user gives a product photo, product frame or storyboard and wants a jewellery reel, necklace or earring video, product ad video, "same style reel", "same output as the reference video", or a consistent product video, even if they do not name this skill. Also fits watches, bags, eyewear and other worn products.
---

# Jewellery reel

The user wants the same result every time: only the product, model and storyboard content change. So timing, framing, camera movement and prompt wording are stored in `assets/template.json`, and `scripts/reel.py` writes them out. Your job is to describe the product accurately, map the storyboard, get the 13 shots and check them. Do not rewrite prompts by hand or change the timing. If the user asks for a different format, say that it leaves the standard format, then edit a copy of the template.

## What always comes out

One folder, `<product-name>-reel/`, containing:

| File | Content |
|---|---|
| `project.json` | Product description, model, outfit, location, storyboard mapping |
| `prompts.md` | Shot table, then image prompt, motion prompt and negative for S01 to S13 |
| `reel.mp4` | 1080x1920, 23.976 fps, 320 frames |
| `contact-sheet.png` | One frame from each shot |
| `qc.json` | PASS, DRAFT or FAIL, with reasons |

## Inputs

- **Product photo** (required). Ask for it if missing. Ideally at least 2000 px wide, because the macro shots crop into it.
- **Storyboard** (images, sketch, PDF or text). If missing, use the template default and say so.
- **Optional:** model photo, outfit, location, music file, finished clips.

Ask one question only if the product photo is missing or it is unclear which product is being sold. Otherwise choose sensible values and list them in the reply.

## Steps

### 1. Set up

```bash
python3 <skill>/scripts/reel.py init <product-name>-reel
```

Copy the product photo into the folder.

### 2. Describe the product in `project.json`

Look at the photo closely and zoom into crops. The `lock` text is what stops the product changing between shots, so write only what you can see and count:

- overall form and number of rows
- main stone: shape (square, octagonal, oval), cut, colour, bezel
- surrounding stones: exact count and shape
- metal colour and finish
- drops: shape, colour, spacing, how they attach
- chain or closure, if visible

Example: "Three-row choker of clear uncut polki stones in yellow-gold bezels. One square emerald-green centre stone in a plain gold bezel, ringed by eight leaf-shaped clear stones. Round ivory pearl drops on gold loops along the whole lower edge."

If part of the product is hidden in the photo, write that it is not visible and tell the user. Do not invent it.

| Field | Meaning |
|---|---|
| `primary` | Main piece. `name` is a short noun ("choker"), `place` says where it is worn ("around the model's neck") |
| `secondary` | Second piece, such as earrings. Set it to `null` for a single product; shots S04, S05, S07, S11 and S12 then switch to single-product framing |
| `hero_detail` | The one detail macros focus on ("square emerald centre stone") |
| `display` | What the product rests on |
| `model`, `outfit`, `location` | One fixed description each, including makeup, bindi, nails and other jewellery, so they stay the same in every shot |

Describe an adult model. Use the user's model photo if they have the right to use it; otherwise describe a new, fictional person. Never recreate the person in the reference video.

### 3. Map the storyboard

The storyboard decides what happens; the template decides when it happens and how it is framed. Give each panel to the shot with the closest role, in order:

| Shot | Frames | Role | Type |
|---|---|---|---|
| S01 | 31 | Hook: putting it on, looking at camera | worn |
| S02 | 20 | Macro of the hero detail | product |
| S03 | 27 | Looking down at it | worn |
| S04 | 18 | Close-up of second piece | worn |
| S05 | 28 | Extreme macro, rotating | product |
| S06 | 24 | Candid glance | worn |
| S07 | 16 | Full set on display | product |
| S08 | 34 | Full outfit, turn | worn |
| S09 | 19 | Tight worn macro, dissolves into S10 | worn |
| S10 | 39 | Hair flick, laugh to camera | worn |
| S11 | 20 | Full set, closer | product |
| S12 | 23 | Close-up in soft light | worn |
| S13 | 21 | End frame, space for a caption | product |

- Write the panel number in `panel`. If a panel changes the action, write one or two sentences in `action`; otherwise leave it `null`.
- Fewer than 13 panels: unused shots keep the template action.
- More than 13 panels: merge neighbours with the same role and list what you merged.
- A panel that conflicts with a shot's type, such as a person in a product shot, moves to the nearest shot of the right type.

### 4. Write the prompts

```bash
python3 <skill>/scripts/reel.py prompts <product-name>-reel
```

It stops with a list if anything is missing or the product description is too thin.

### 5. Get the 13 shots

Put files in `frames/` as `S01.png` or `S01.mp4`, or set `source` in `project.json`. A clip is used before a still of the same name.

**Product shots (S02, S05, S07, S11, S13): crop the real photo first.** A crop cannot get the product wrong; a generated image can. Set `source` to the photo and `crop` to `[centre x, centre y, width]`, each from 0 to 1. Use visibly different crops, or the cuts will not be felt. Generate these shots only if the photo's background or resolution is unsuitable.

**Worn shots (S01, S03, S04, S06, S08, S09, S10, S12)** come from the user's own frames or clips, or from an image and video generator:

1. Check which generator is connected and read its current documentation for model names and limits. Generation costs money, so state the number of images and clips and get a yes first.
2. Make S01 from its prompt with the product photo attached. Get the user's approval of the face, outfit and product.
3. Make the other worn images with both the product photo and the approved S01 attached. This keeps the same person and product.
4. Compare each image with the product photo (step 6) before animating it. Then animate that image as the first frame, using the motion prompt. Pick the best moment of the clip with `in` (seconds).

With no generator connected, do not pretend otherwise. Deliver `prompts.md` and a draft reel, and say which shots the user needs to make.

### 6. Build and check

```bash
python3 <skill>/scripts/reel.py build <product-name>-reel
```

Add `--draft` if shots are missing; they appear as labelled grey cards. Building takes about a minute. Stills get the template's camera move automatically. Set `music` to a track the user has the rights to (about 105 to 110 BPM suits the cuts); without one the audio is silent.

Then open `contact-sheet.png` beside the product photo and check every shot:

- [ ] Main stone has the same shape and colour
- [ ] Surrounding stones have the same count and shape
- [ ] Same rows, drops, metal colour and chain
- [ ] Same face, hair, bindi, bangles and outfit in all worn shots
- [ ] Hands have five normal fingers and do not cover the hero detail
- [ ] No text, logo or watermark

`qc.json` checks the file, not the product, so PASS does not cover this list. Remake a failed shot up to twice. If it still fails, use a photo crop or the user's own frame, or report it.

## Reply format

Use this every time:

```
Reel: <product name>, <PASS | DRAFT | FAIL>
Files: reel.mp4, prompts.md, contact-sheet.png
Shots: <n> from your photo or frames, <n> generated, <n> missing (<ids>)
Product match: <all shots match | shot id and what is different>
I assumed: <model, outfit, location, anything not visible in the photo>
Next: <one action, only if needed>
```

## More detail

Read `references/reference-analysis.md` when the user asks why a shot is built this way, or when you need the exact measurements of the original video.
