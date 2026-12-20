#!/bin/bash
# Run in a separate working copy with sufficient space and CPU/GPU resources.
set -euo pipefail
export WIDTH=3840 SAMPLES=64
mkdir -p /var/tmp/sun
export PATH=/var/tmp/sun/venv/bin:$PATH CARGO_TARGET_DIR=/var/tmp/sun/target
cargo run
node motion/curves.mjs
for file in blender/plates/*.png;do
 if [ "$(identify -format %w "$file")" != 3840 ];then
  "${BPY:-/var/tmp/sun/b/bin/python}" blender/scripts/sets.py "$(basename "$file" .png)"
 fi
done
bash production/build.sh
cargo run -- 3840
bash production/export.sh
