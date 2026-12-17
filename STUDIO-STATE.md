# STUDIO STATE

> Read this first before every editing session.

---

## Status: READY

Skill installed: `.claude/agents/video-editor.md`  
Last updated: 2026-12-17

---

## Folder Structure

```
brand/              → Design system (save brand/design-system.md after first video)
references/         → Reference creator style samples
inbox/              → Drop your raw video + clips here
projects/           → One folder per video project
renders/            → Final MP4 outputs
notes/editing-rules.md  → Rules learned from your feedback
```

---

## Videos Edited

| Date | Video | Output | Notes |
|------|-------|--------|-------|
| 2026-12-17 | learning_to_learn (session 1) | renders/learning_to_learn_final.mp4 | First render — static motion graphics (needs animated rebuild) |

---

## Brand (established this session)

| Property | Value |
|----------|-------|
| Format | 9:16 vertical |
| Caption style | Snapchat 2-tier: small support + BIG key word |
| Key word color | Gold #F5C43C |
| Background | Deep navy #060912 with grain + vignette + bloom |
| Font (key word) | Inter ExtraBold 112px |
| Font (support) | Inter SemiBold 44px |
| Font (labels) | JetBrains Mono Bold 24px |
| Circle PiP | 230px, bottom center, accent ring 5px |
| Caption position | y ≈ 1300-1480 in 1080×1920 |
| Hard NOs | No stroke on text, no flat backgrounds, no glass box on captions, no PiP in corner |

---

## Tools Available

- Python 3 + PIL/Pillow — image compositing
- ffmpeg 6.1 — video processing
- Whisper (medium model) — transcription
- Playwright + Chromium — HTML/CSS animation rendering
- JetBrains Mono, Inter (ExtraBold/Bold/SemiBold) — installed fonts

---

## Next Steps

When user uploads next video → skill auto-loads → run intake questions first.
