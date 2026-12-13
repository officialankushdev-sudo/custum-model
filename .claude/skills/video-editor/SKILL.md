---
name: video-editor
description: The user's personal AI video editor. Use whenever they give a video or footage to edit, ask for captions, motion graphics, glass/SaaS animation, reels, sound effects, or a creator's style. Runs the pipeline in /home/user/custum-model/AI-Video-Editor with HyperFrames, FFmpeg, Whisper and yt-dlp, asks what it needs, shows a storyboard, and renders only after approval.
---

# Video Editor

Workspace (in the git repo, so it persists): `/home/user/custum-model/AI-Video-Editor/`

```
raw-footage/   user's clips        reference/   style reels (git-ignored)
export/        final videos        style-sheet.md   the house style (follow it)
projects/<name>/   one HyperFrames project per video
setup.sh       restores tools on a fresh machine
```

## 0. Before anything
- Run `bash AI-Video-Editor/setup.sh` if `whisper`, `yt-dlp` or `~/.claude/skills/hyperframes` are missing (pip installs and home-dir skills vanish when the cloud machine resets).
- Load the `/hyperframes` skill and read its `references/types/vertical.md`, `captions.md`, `overlays.md`, `motion.md`, `sound.md` before building. Load `/media-use` for grading and audio.
- Read `AI-Video-Editor/style-sheet.md`. Never invent a style; if it is missing, build it (step 2).

## 1. Ask, don't guess (only what is unknown)
Video topic and exact spoken words (confirm the translation if captions are in another language), caption language, name/channel/tagline for a lower third, logo or brand colour, music (own track, or sound effects only), output size (default 1080x1920, 30 fps), platform. Never put placeholder text on screen.

## 2. Style
- Reference files in `reference/` or links: `yt-dlp` (YouTube may block with a bot check; then ask the user to upload the file).
- Write measured values (hex, fonts, px, seconds) to `style-sheet.md`. Reference footage is for studying style only; never reuse its footage or music.

## 3. Understand the footage
- `ffprobe` size, fps, duration. Re-encode to the target size with `-g 15` into `projects/<name>/assets/`.
- Transcribe with Whisper **`--model medium --language hi`** (or the real language) with `--word_timestamps True`. The `base` model produced nonsense on Hindi/Hinglish. Add `--task translate` for an English draft. Read the transcript; use silencedetect for pauses.
- Locate the face (contact sheet) and keep captions and glass off it.

## 4. Storyboard, then STOP
Table of beats: time, what is said, what is on screen, sound. Include a still preview (`npx hyperframes snapshot --at ...`) and every open question. Do not render until the user approves. Apply their changes and re-show.

## 5. Build (HyperFrames)
- `npx hyperframes init projects/<name> --skip-skills --skill=hyperframes`; root `index.html` plus one scene file per kind (`compositions/caps.html`, `fx.html`).
- Grade footage with `npx hyperframes media-treatment --selector '#footage' --grading '<json>' --apply`.
- SFX: bundled real sounds in `~/.claude/skills/media-use/audio/assets/sfx/` (whoosh-short, whoosh-cinematic, pop, click-soft, sparkle, impact-bass-1, riser, ...). Do not synthesize tones. Each effect lands on a visible action; different lanes where they overlap.
- Music: user's own track, or HeyGen catalog after a free sign-in. Never ship unlicensed music.
- Run `npx hyperframes check --json`; fix errors, weigh warnings; look at `snapshot` frames and read them.

## 6. Render and verify
`npx hyperframes render` to `export/<name>-<date>.mp4` (preview low-res first if slow). Then check frames, caption sync, no black frames, loudness (`npx hyperframes audio <file> --json`; speech about -16 to -14 LUFS, true peak under -1 dBTP). Say audio was measured, not heard.

## Rules
- Captions never cover the face; one accent word per group; titles land and stay still.
- Keep everything editable (text in HTML, variables, stable ids).
- Commit workspace changes to the working branch; never commit reference downloads or rendered MP4s.
