# Reel covers: 4 strategies

1080×1920 (9:16) covers. Faces, headlines and pills all sit inside the centre 1080×1440 (3:4) area, so they survive the Instagram profile-grid crop. Every hook is something the video actually says or pays off.

| # | File | Strategy | Hook | Why it works | Best for |
|---|---|---|---|---|---|
| 1 | `out/v1-curiosity.jpg` | **Curiosity gap** | "YE 1 SKILL" + a locked, blurred word | His sideways glance and the arrow lead the eye to the hidden word, and the only way to see it is to watch. The video reveals "LEARNING" at 0:18. | Feed and Explore: cold audiences |
| 2 | `out/v2-stakes.jpg` | **Stakes / fear of AI** | "AI bhi ise REPLACE nahi kar sakta" | It taps the biggest current anxiety (AI taking jobs). A direct stare and red-on-black signal seriousness, and the crossed-out robot makes it readable in half a second. | Students and working professionals; highest share potential |
| 3 | `out/v3-authority.jpg` | **Authority / proof** | "1000s of BOOKS sirf 1 SKILL pe" | Social proof by volume, plus named methods (Active Recall, Feynman) that signal real substance. It uses the reel's own paper-navy-mustard look, so the cover matches the video. | Profile grid: builds a consistent, trusted brand |
| 4 | `out/v4-timely.jpg` | **Timely ranking** | "#1 SKILL for 2027" | A number plus a year is the classic click formula ("what should I learn next year?"). It's timed for the New Year, with a loud yellow sunburst and sticker cutout that stand out in the feed. | Posting late Dec – Jan |

**A/B suggestion:** test V1 against V2 first, since they are the most different (curiosity vs. fear). Keep V4 for the New Year window.

**Edit and re-render:** change the text in each `v*.html`, then run `NODE_PATH=$(npm root -g) node render.js` (it needs Playwright).

---

# Round 2: clean, minimal covers (`out/v2/`)

These are flat and static: one idea each, at most 5 words, no cutouts, no mic in frame. Each was checked at real feed size (about 180 px wide) and inside the 3:4 profile-grid crop.

| # | File | Style | Hook | The idea |
|---|---|---|---|---|
| 1 | `v1-faceless.jpg` | Faceless: product label | "YE SKILL · EXPIRY DATE: NEVER" | Treats a skill like a product with an expiry date, and this one never expires. A red stamp on cream stands out in a feed of faces. |
| 2 | `v2-face.jpg` | Face: eyes-only close-up | "SEEKHNA SEEKHO." | A black-and-white strip of a direct stare (AI-upscaled from the original frame) between two words. Eye contact stops the scroll, and the two words are the whole video in Hinglish. |
| 3 | `v3-list.jpg` | Unique: crossed-out list | Coding, Editing, Design, Marketing struck out; LEARNING ✓ | Readers get it in one glance: every skill changes, one survives. The provocation pulls in people from those fields. |
| 4 | `v4-key.jpg` | Unique: one-symbol metaphor | "HAR SKILL KI MASTER KEY" | Learning how to learn unlocks every future skill. A single gold key on navy reads as premium. |

Edit any `v2/*.html` file, then run `NODE_PATH=$(npm root -g) node render2.js`.
