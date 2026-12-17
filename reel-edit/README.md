# Reel edit: "Ek skill jo kabhi outdated nahi hoti"

An edited 9:16 talking-head reel: punch-in zoom cuts, word-timed Hinglish captions, headlines on the ceiling, and five motion-graphic inserts on the key lines.

| File | What |
|---|---|
| `out/learning-how-to-learn-reel.mp4` | Final video, 1080×1920, 30 fps, 63.5 s, −14 LUFS |
| `out/learning-how-to-learn-reel.srt` | Full narration subtitles (Roman Hinglish) |
| `storyboard/index.html` | Illustrated 8-frame storyboard of the edit |
| `CUE-LIST.md` | Every cut, insert and caption, with times and frames |
| `src/content.ts` | **Edit this** to change captions, headlines, zoom cuts or insert timings |
| `src/reel.tsx`, `src/style.css` | Scenes and look |

## Re-render

The source footage is not in git. To regenerate it, put the original take at `public/source.mp4`, then run:

```bash
npm ci
ffmpeg -i public/source.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30" \
  -c:v libx264 -crf 16 -c:a aac -ar 48000 public/footage.mp4
npm run studio                                   # preview / tweak
npx remotion render src/index.tsx EditedReel out/raw.mp4 --crf=18
ffmpeg -i out/raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a aac -b:a 192k out/learning-how-to-learn-reel.mp4
```
