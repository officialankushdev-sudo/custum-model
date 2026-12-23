---
name: topo-editorial-style
description: Build landing pages, portfolios and personal-brand sites in the "Topo Editorial" style. It uses an off-white and deep-olive palette with a single neon-lime accent, heavy uppercase grotesk mixed with didone serif accent words, topographic contour-line backgrounds, a cursor-reveal hero, marquee strips, a scroll-lit manifesto, a scattered parallax photo gallery and section-by-section background colour shifts. Use it whenever the user asks for this style or for a "topo", "athlete portfolio", "editorial sporty" or "lime and olive" look, or points at the reference demo in design/topo-editorial.
---

# Topo Editorial style

This is a premium, editorial, sporty personal-brand look. It feels like a magazine layered on a contour map. The lime is loud, everything else is calm, and the motion is slow and smooth.

A working reference lives at `design/topo-editorial/index.html`. Open it and copy patterns from it before writing new code.

**Originality rule:** take only the style (palette, type pairing, layout patterns, motion). Never copy a real person's or brand's name, logo, photos, copy or trademarks. Use the user's own content or neutral placeholders.

## 1. Design tokens

```css
:root{
  --paper:#F4F4ED;   /* base light background */
  --ink:#111112;     /* text on paper */
  --olive:#282C20;   /* dark sections, CTA text */
  --olive-2:#343A26;
  --moss:#5E6155;    /* gallery / mid section */
  --sage:#DDE1D2;    /* text on dark */
  --sage-dim:#B4B8A5;/* secondary text on dark */
  --lime:#D2FF00;    /* NEON: CTA button, script overlays, tiny glyphs only */
  --lime-soft:#B2C73A;/* accent words on dark backgrounds */
  --sans:"Mona Sans",Arial,sans-serif;          /* Google Fonts */
  --serif:"Bodoni Moda","Didot",serif;           /* high-contrast didone */
  --script:"Caveat",cursive;                     /* signature / scribble */
  --ease:cubic-bezier(.22,1,.36,1);
}
```

Colour rules:
- Use only these three backgrounds: paper, olive and moss. Never pure white or pure black.
- Neon `--lime` takes up less than 3% of any screen. Use it for the CTA, one script overlay and tiny glyphs.
- Accent words inside headlines use `--lime-soft` on dark and `--olive` on light.

## 2. Typography

| Role | Font | Size | Weight | Tracking | Case |
|---|---|---|---|---|---|
| Display headline | sans | clamp(44px, 6.6vw, 100px) | 700–800 | -0.035em | UPPER |
| Accent word in headline | serif | same size | 400 | -0.04em | UPPER |
| Section title (stacked) | serif line over sans line | 60–118px | 400 / 800 | -0.03em | serif Title, sans UPPER |
| Body | sans | 16–17px | 400 | -0.01em | sentence |
| Quote | serif | 22px, line-height 1.05 | 400, `<b>` = 500 + brighter colour | -0.01em | sentence |
| Micro-label / caption | sans | 10px | 800 | 0.02em | UPPER (e.g. `CHAMONIX, 2023`) |
| Signature / scribble | script | 30–150px | 700 | — | lower, rotated -6° to -12° |

Line-height on display text is very tight (0.8–0.95). The **logo** is a stacked pair: a serif first line over a heavy sans uppercase second line, about 31–34px each, line-height 0.86.

## 3. Layout and components

1. **Fixed header**: logo top-left, a small script monogram in the centre, and on the right a lime CTA (50px tall, 8px radius, uppercase 800, bag icon) next to a square 50px outlined menu button made of two offset bars. The header colour swaps with the section theme.
2. **Hero (100vh, paper)**: one big centred subject anchored to the bottom edge (portrait, product or object). On top sits a patterned "livery" layer that the **cursor peels away** through a circular mask (`mask: radial-gradient(circle 220px at var(--x) var(--y), transparent 98%, #000)`), with a dashed ring that follows the pointer. Add a notched "next event" card bottom-left (`clip-path` with a tab notch, 1.5px border, micro-labels) and a stacked serif/sans tag bottom-right.
3. **Marquee band (olive)**: a micro-label intro, then two full-bleed rows moving in opposite directions. Row 1 is a serif outline with a scanline fill (`-webkit-text-stroke` plus a striped `background-clip:text`) in lime-soft. Row 2 is solid sans in sage. A desaturated media frame sits centred on top of both rows.
4. **Manifesto (olive)**: centred, huge uppercase paragraph with 3–4 serif lime-soft accent words. Every word starts at 15% opacity and lights up as you scroll through the section.
5. **Scattered gallery (moss)**: absolutely positioned figures of varied sizes and aspect ratios spread across a section of about 200vh. Each has a micro-label caption above it (`PLACE, YEAR`), is grayscale/sepia by default and turns full colour on hover. Each moves at its own parallax rate (`data-par` from -0.3 to 0.35). Mix in serif quotes followed by a lime script signature. On mobile, collapse it to a single column.
6. **Split headline (paper)**: two side-by-side links, each a serif word over a sans word (e.g. `On / TRAIL`, `Off / TRAIL`) with a short body line under it. On hover a giant neon script word scales and rotates in over the type, with a 2px olive stroke.
7. **Footer (olive, at least 90vh)**: a giant one-line wordmark (about 15.5vw) that mixes a serif lime-soft word with a sans sage word, plus micro-label meta in the corners.

## 4. Signature background: topographic contours

A fixed full-screen SVG behind everything, made of perturbed concentric rings around 3–4 centres. Use 1.4px strokes with no fill. Stroke colours: `rgba(40,44,32,.14)` on paper, `rgba(178,199,58,.16)` on olive, `rgba(221,225,210,.08)` on moss.

```js
const centres=[[250,800,9],[1250,250,10],[900,900,6],[1500,850,5]]; // x,y,rings
// for each ring k: r=k*70; radius wobble w=1+.22*sin(3a+ci+k*.3)+.12*sin(5a-k*.5+ci*2)
// point = (cx+cos(a)*r*w*1.3, cy+sin(a)*r*w), a in 0..2π step π/48, closed path
```

## 5. Motion

- **Theme shift**: each `<section data-theme="light|dark|moss">`. An IntersectionObserver with `rootMargin:'-50% 0px -50% 0px'` sets `body.dataset.theme`. The body background, text colour, header colour and contour stroke all change over `.9s var(--ease)`. This colour shift while scrolling is the core of the style.
- **Reveal**: `.reveal` fades in from opacity 0 and translateY(40px) over 1s on the ease curve, once.
- **One rAF loop** for the marquee (time plus scroll-driven), the gallery parallax and the manifesto word lighting.
- Hover: buttons lift 2px and the CTA gets a lime glow. Photos go from grayscale to colour and scale to 1.02 over .7s.
- Always respect `prefers-reduced-motion`: turn off transitions and light every word.

## 6. Imagery: ask the user for it, don't fake it

The style depends on real photography. If you have no images, **give the user prompts and ask them to generate the images**, then build with what they send back. Colour-block placeholders make the page look flat. Use one consistent person and a lime/olive/black wardrobe throughout. The reference demo's files live in `design/topo-editorial/assets/`.

| File | Use | Prompt essentials |
|---|---|---|
| `hero-portrait.png` | Hero base layer | Head and shoulders, straight on, centred, shoulders touching the bottom edge, plain off-white background, dark patterned jacket, editorial studio light |
| `hero-livery.png` | Hero top layer (the cursor peels it away) | **Make it from the portrait image** so the framing matches exactly; same person wearing a full-face helmet or mask with a lime #D2FF00 and black swirl pattern |
| `message.jpg` | Frame on the marquee band | Close-up looking into the camera, muted grey background |
| `g1–g6.jpg` | Scattered gallery | Candid editorial moments: gala suit, action outdoors, a trophy win (the large centre shot), helmet close-up, a warm moment with pets, behind the scenes |
| `on.png` / `off.png` | Split section, left and right | Helmet in profile facing right / the same person's head in profile, plain background |
| `signature.png` | Hero tag, quotes | Black handwritten autograph on white, one flowing stroke with an underline |

Preparing the images:
- If the user sends one collage, find the white gutters (rows/columns of pure white), crop each panel, upscale it 3× with LANCZOS and apply a light unsharp mask.
- For hero and split cutouts: scale each channel so the background becomes pure white, flood-fill from the borders to find the background, then save a PNG with a feathered alpha (MinFilter(3) plus GaussianBlur(1.5)). Don't use `mix-blend-mode:multiply`: sections with `z-index` isolate it, so it has no effect.
- Signature: convert to an alpha mask (`alpha=(235-gray)*2.2`) and render it as `background:currentColor; mask:url(signature.png)` so it can be recoloured lime or olive.
- Gallery images use `object-fit:cover` with `--ar` set to the crop's real aspect ratio.
- In the hero, the cursor hole should drift slowly over the eyes until the user moves the mouse (`--x≈54–63%`, `--y≈29%`).

## 7. Checklist before shipping

- [ ] Only paper, olive and moss backgrounds, and the theme changes per section
- [ ] Every big headline mixes sans uppercase with serif accent words
- [ ] Neon lime is used sparingly (CTA plus one or two accents)
- [ ] Contour background is visible but faint
- [ ] Captions are 10px, 800 weight, uppercase
- [ ] Cursor-reveal hero, marquee, scroll-lit manifesto, parallax gallery, split hover
- [ ] Mobile: gallery stacks, decorative extras are hidden, nothing overflows horizontally
- [ ] No real person's or brand's name, logo, photos or copy
