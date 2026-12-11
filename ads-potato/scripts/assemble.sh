#!/usr/bin/env bash
# Encode each part from its PNG frames, join with the concat demuxer,
# then burn captions and add the mixed soundtrack -> final.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p renders/parts
for p in 1 2 3 4; do
  ffmpeg -loglevel error -y -framerate 30 -i renders/part$p/f_%04d.png \
    -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p renders/parts/part$p.mp4
done
printf "file 'part1.mp4'\nfile 'part2.mp4'\nfile 'part3.mp4'\nfile 'part4.mp4'\n" > renders/parts/concat.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i renders/parts/concat.txt -c copy renders/parts/joined.mp4
ffmpeg -loglevel error -y -i renders/parts/joined.mp4 -i audio/mix_full.wav \
  -vf "subtitles=edit/captions.ass:fontsdir=assets/fonts" \
  -map 0:v -map 1:a -c:v libx264 -crf 18 -preset slow -profile:v high -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest final.mp4
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact final.mp4
