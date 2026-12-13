#!/usr/bin/env bash
# Restores the video-editing tools on a fresh cloud machine. Safe to re-run.
set -e
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
pip3 install -q --break-system-packages yt-dlp openai-whisper 2>/dev/null || pip3 install -q yt-dlp openai-whisper
npx -y hyperframes skills update
echo "ffmpeg: $(ffmpeg -version | head -1)"; echo "yt-dlp: $(yt-dlp --version)"; echo "node: $(node --version)"; whisper --help >/dev/null && echo "whisper: ok"
npx -y hyperframes --version
