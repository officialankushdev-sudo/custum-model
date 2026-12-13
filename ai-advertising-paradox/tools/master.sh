#!/bin/bash
# Audio master (EQ + two-pass loudnorm to -14 LUFS / -1.5 dBTP) and final H.264/AAC encodes.
set -e
cd "$(dirname "$0")/.."
PRE="highpass=f=32,equalizer=f=90:t=q:w=1.0:g=-2.5,equalizer=f=4500:t=q:w=1.2:g=1"
J=$(ffmpeg -hide_banner -i audio/mix_premaster.wav -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i audio/mix_premaster.wav -af "$PRE,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a pcm_s24le -ar 48000 audio/mix_master.wav
V="-c:v libx264 -preset slow -profile:v high -level 4.2 -b:v 16M -maxrate 20M -bufsize 32M -pix_fmt yuv420p -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709"
A="-c:a aac -b:a 320k -ar 48000"
ffmpeg -v error -y -i render/out/picture_clean.mp4 -i audio/mix_master.wav -map 0:v -map 1:a \
  -vf "ass=render/captions.ass:fontsdir=fonts" $V $A -movflags +faststart -shortest deliverables/The_AI_Advertising_Paradox_FINAL.mp4
ffmpeg -v error -y -i render/out/picture_clean.mp4 -i audio/mix_master.wav -map 0:v -map 1:a \
  $V $A -movflags +faststart -shortest deliverables/The_AI_Advertising_Paradox_CLEAN_no_captions.mp4
echo MASTER_DONE
