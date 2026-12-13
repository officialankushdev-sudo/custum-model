# AI Video Editor — Cloud Setup

## Folder structure
```
AI-Video-Editor/
├── raw-footage/     ← drop your unedited clips here
├── reference/       ← reels whose style you want to copy
├── export/          ← finished videos saved here
└── hyperframes/     ← motion graphics engine (cloned)
```

## Installed tools
| Tool | Version | Purpose |
|------|---------|---------|
| FFmpeg | 6.1.1 | Cut, trim, join, export |
| Whisper | openai-whisper | Word-by-word captions |
| yt-dlp | 2026.12.12 | Download reference reels |
| HyperFrames | cloned | Motion graphics → MP4 |
| Node.js | v22 | HyperFrames runtime |

## How to use
Just drop footage into `raw-footage/` and tell Claude:
> "I have a video ready — let's edit it."

Claude will walk you through every step.
