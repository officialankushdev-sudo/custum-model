# The AI Advertising Paradox — production project

A 60-second faceless 9:16 documentary (1080×1920, 30 fps, H.264/AAC 48 kHz). Every frame is composited programmatically from the four supplied ads, original motion graphics, the supplied ElevenLabs narration, and an original synthesised score and sound design.

## Deliverables (`deliverables/`)
| File | What |
|---|---|
| `The_AI_Advertising_Paradox_FINAL.mp4` | Final video with burned-in captions, −14 LUFS / ≤ −1 dBTP |
| `The_AI_Advertising_Paradox_CLEAN_no_captions.mp4` | The same video without captions (for adding captions in CapCut) |
| `the_ai_advertising_paradox.srt` | Full subtitles for the narration |
| `stems/` | Narration, music and SFX stems plus the full mix (48 kHz / 24-bit WAV) |
| `motion_graphics_clips/` | Each scene as its own silent clip, ready to rearrange in CapCut |
| `overlays_alpha/` | "WHY?" and final-message typography as ProRes 4444 with alpha |

Not committed to git (size): the MP4s, stems, clips, overlays, source ads and extracted frames. Rebuild them with the steps below, or use the copies sent in chat.

## Documents (`docs/`)
- `01_source_footage_inventory.md`: useful timestamps in all four ads
- `02_edit_decision_list.md`: scene-by-scene EDL (source in/out, graphics, SFX)
- `03_asset_and_source_credits.md`: footage, headline sources, fonts, audio
- `04_production_notes_and_qc.md`: decisions, limitations and QC results
- `narration_words.json`: word-level timing of the narration

## Rebuild
```bash
pip install numpy scipy pillow faster-whisper   # Chromium + Playwright must be available
python3 tools/extract_frames.py                 # cut excerpts from source/*.mp4 into render/frames
tools/render_all.sh                             # render the picture (render/composition.js) in 3 parallel workers
python3 tools/build_audio.py                    # original score + SFX + stems + premaster
python3 tools/captions.py                       # ASS (burned-in) + SRT captions
tools/master.sh                                 # loudness master + final encodes
```
`render/composition.js` holds the whole animation as a deterministic function of time (`renderFrame(t)`). Scene timings, layouts and copy can be edited there. `node tools/render.js stills <dir> <t…>` renders review stills.
