#!/bin/bash
# Renders the clean picture (no captions) in 3 parallel segments and joins them.
set -e
cd "$(dirname "$0")/.."
mkdir -p render/out
node tools/render.js video render/out/seg0.mp4 0 600 &
node tools/render.js video render/out/seg1.mp4 600 1200 &
node tools/render.js video render/out/seg2.mp4 1200 1800 &
wait
printf "file 'seg0.mp4'\nfile 'seg1.mp4'\nfile 'seg2.mp4'\n" > render/out/segs.txt
ffmpeg -v error -y -f concat -safe 0 -i render/out/segs.txt -c copy render/out/picture_clean.mp4
echo DONE
