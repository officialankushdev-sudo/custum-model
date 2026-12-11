#!/usr/bin/env bash
# Full render: each part at 100%, one after another (Blender uses all cores).
cd "$(dirname "$0")/.."
for p in 1 2 3 4; do
  /opt/tools/blender-4.2.9-linux-x64/blender -b -P scripts/build.py -- --part $p --anim --pct 100 --samples 6 \
    2>&1 | grep --line-buffered -E "FRAME|Error" > renders/log_part$p.txt
done
scripts/assemble.sh > renders/log_assemble.txt 2>&1
echo DONE
