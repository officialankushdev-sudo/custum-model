# AI image prompt: "Master this skill" cover

Use it in any text-capable image model (ChatGPT / GPT-image, Ideogram, Midjourney v7, Gemini). Ideogram and GPT-image render text most reliably.

## Main prompt

```
Minimal flat graphic design, vertical 9:16 Instagram Reel cover, 1080x1920.
Plain off-white background (#FAFAF7), no texture, no gradient, no people, no photos.

TOP (left-aligned, upper third): bold condensed uppercase headline in two lines,
"MASTER" / "THIS SKILL" — font like Anton or Bebas Neue, black (#111111),
the word "SKILL" in mustard gold (#D99A00). To the right of the headline, a simple
flat gold (#D99A00) skeleton key icon, rotated about -40 degrees, solid geometric
shapes, no shading.

Under the headline, a thick black horizontal divider line.

MIDDLE (left-aligned list, large bold rounded sans like Poppins ExtraBold, grey #A3A3A3),
four lines, each with a thick red (#E0201B) strikethrough line across the word:
"Coding"
"Editing"
"Design"
"Marketing"

BOTTOM: one more list item in huge black bold condensed type that is heavily
Gaussian-blurred so the word is completely unreadable (a soft dark smudge),
with a solid green (#16A34A) circle check mark icon to its right, sharp and not blurred.

Style: clean editorial, lots of white space, high contrast, flat vector, static,
no shadows, no 3D, no clutter, no extra text, no logos, no watermark.
Keep all elements inside the central 3:4 area.
```

## Negative prompt (Midjourney `--no`, or Stable Diffusion negative)

```
people, face, hands, photo, 3D, gradient background, texture, glow, neon, emoji,
extra words, misspelled text, watermark, logo, border frame, busy background
```

## Midjourney suffix

```
--ar 9:16 --style raw --stylize 50 --v 7
```

## Tips

- AI models often misspell or blur the wrong word. Generate 4 options and pick the one where only the bottom word is blurred.
- For the blur, it can help to ask for the word "LEARNING" first and then blur it in an editor. Many models refuse to draw unreadable text on purpose.
- The coded version (`../../v3/master-list.html`) is pixel-exact. Use the AI version only if you want a different texture or style variation.

---

# v2 prompt: dark, 3D, high-contrast (`master-3d.jpg`)

```
Premium 3D-styled graphic design, vertical 9:16 Instagram Reel cover, 1080x1920, no people.
Background: deep midnight indigo (#0A0D24) with a soft royal-blue spotlight glow behind the
headline and a faint purple glow at the bottom, subtle dark vignette, smooth and clean.

Top-left headline in a smooth, rounded, extra-bold geometric sans (like Poppins Black),
with a short 3D extruded edge and a soft drop shadow:
line 1 "MASTER" in glossy white, line 2 "THIS SKILL" in warm glowing gold (#FFC93C).
Top-right: a glossy 3D gold skeleton key, metallic gradient with highlights, tilted
diagonally, casting a soft shadow and a faint gold glow.
Thin gold gradient divider line below the headline.

Left-aligned list in muted lavender-grey (#7E84B3), large bold rounded sans,
each word crossed out with a glowing red-coral (#FF2E4D) strike line:
"Coding" / "Editing" / "Design" / "Marketing".

Bottom: a frosted-glass rounded rectangle (glassmorphism, white border, soft inner
highlight) hiding a glowing gold word behind it, completely unreadable, only a warm gold
blur visible. To its right, a glossy 3D green check-mark badge (#22C55E) with a highlight.

Clean, professional, high contrast, cinematic lighting, minimal, no extra text,
no logos, no watermark. Keep all elements in the central 3:4 area.
```

Negative: `people, face, photo, clutter, extra words, misspelled text, readable hidden word, neon overload, grunge, watermark, logo`

Midjourney: `--ar 9:16 --style raw --stylize 100 --v 7`
