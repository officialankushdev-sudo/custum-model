# Production notes, decisions and QC

## Decisions where the brief and the material differed
1. **Duration: 60.0 s, not 70–80 s.** The supplied narration runs 57.8 s. As the brief asks, the edit follows the recording; the final statement holds for about 2.5 s after the last word.
2. **The recording differs slightly from the script:**
   - It says "but **people** saw it as a way of cutting costs" (script: "some viewers").
   - It says "nearly impossible without it" (no "at that scale").

   The captions and SRT follow the recording. The graphics still frame cost-cutting strictly as **perception**: "PERCEIVED COST CUTTING", with "AUDIENCE INTERPRETATION — NOT A CONFIRMED COMPANY MOTIVE".
3. **Asset mapping (confirmed by the producer and by on-screen text in the files):**
   - Secret Santa = 2024 AI ad (© 2024, "*Created by Real Magic AI")
   - Holidays Are Coming = 2025 AI ad (© 2025, "Created by Real Magic AI")
   - The Joyful Sound of the Holidays = human-made live-action ad
   - Cadbury = Shah Rukh Khan ad
4. **The live-action Coca-Cola ad** appears in the "emotion people already connected with" scene. It is labelled "LIVE-ACTION · HUMAN-MADE COCA-COLA AD", not as the specific 1995 original that the AI ads reimagined; that original wasn't supplied, so nothing is claimed about it. The Kohl's frame at the start of that download is excluded.
5. **No year is shown for the Cadbury campaign,** because the supplied file doesn't state one. Its AI use is asserted only by the narration, as the brief instructs.
6. **Criticism evidence:** three headlines were checked word-for-word against the live pages and are typeset with outlet and date (see `03_asset_and_source_credits.md`). Nothing is presented as a screenshot, and no comments, posts or statistics were invented.
7. **Illustrative elements are labelled.** The ~190-tile replication grid and the neighbourhood map carry "ILLUSTRATIVE" labels. Store categories on the grid tiles are generic. The five named stores come only from the ad's own subtitles ("Stores named in this version of the ad").
8. **No generated likenesses.** No AI-generated people, logos, products or Shah Rukh Khan footage were created. Every face and product shown is original ad footage.
9. **Framing:** the 16:9 ads are shown in editorial panels, or as full-bleed 9:16 crops where a crop keeps the faces and logos intact. There are no blurred duplicate backgrounds. The Cadbury file's 24 px letterbox bars are cropped off. Full-bleed Cadbury shots are zoomed slightly so the ad's own burned-in subtitles don't appear half-cut at the frame edge.

## Audio
- **Narration:** high-pass at 70 Hz and gentle 2.5:1 compression. No noise reduction, because the ElevenLabs file is already clean.
- **Music:** an original three-phase score (investigation pulse in D minor, then felt piano and strings in F major, then a revelation build and resolution to F add9).
  - Silences at "But why?", "But wait…" and "So, what was the difference?".
  - Automatic ducking of about 6 dB under the voice.
- **SFX:** synthesised and placed on visual events (cut snaps, locks, paper, marker, pulse, replication pops, bells, final hit). There is no whoosh on every cut.
- **Master:** high-pass at 32 Hz, a −2.5 dB low cut at 90 Hz, and two-pass EBU R128 loudness normalisation.

## QC results (final file)
| Check | Result |
|---|---|
| Container / codecs | MP4, H.264 High, yuv420p, BT.709 SDR, AAC-LC 48 kHz stereo 320 kbps |
| Resolution / frame rate / duration | 1080×1920, 30 fps, 60.000 s |
| Video bitrate | ≈ 15 Mbps average (16 Mbps target, 20 Mbps max) |
| Loudness | −14.0 LUFS integrated, LRA 2.2 LU |
| True peak | −1.4 dBTP (target ≤ −1) |
| Clipping | none |
| Black frames (blackdetect) | 0 |
| Missing fonts / media | none (fonts embedded from `fonts/`; all frame references resolved) |
| Opening order | Coca-Cola full-bleed at 0.0 s, hard cut to Shah Rukh Khan at 1.35 s |
| Spelling | Coca-Cola, Cadbury, Shah Rukh Khan, kirana, Fashinova Emporium, Siddhivinayak Electronics checked |
| Watermarks | none added |

## Review method and limitations
- **Visual review without sound:** contact sheets of about 60 timepoints, including every transition, were reviewed and corrected over several passes (crop positions, overlaps, text collisions, mask timing).
- **Audio review:** I can't listen to audio. Sync is driven by the word-level narration timings, and the mix was checked with level meters and spectrograms. **Please listen through once.** If you'd prefer a commercially licensed track, the separate stems let you swap the music in CapCut without touching the narration or SFX.
- Full-bleed shots crop 720p sources to 9:16, so they are upscaled and slightly soft. They are used only briefly; longer looks are shown in panels.
- The Cadbury ad's original English subtitles stay visible inside the panels. They are part of the authentic footage and carry the store names the story relies on.
- The alpha overlays are ProRes 4444 `.mov` files. CapCut desktop generally imports these. If your version doesn't, use the matching scene clips from `motion_graphics_clips/`.
