#!/bin/bash
set -e
source scripts/hf-env.sh
tool=node_modules/.bin/hyperframes
mkdir -p hyperframes/assets previews quality-control intermediate
node -e "const c=require('./src/config/timeline.json');require('fs').writeFileSync('hyperframes/assets/power.js','window.solarFraction='+c.solar/c.load+';')"
cp node_modules/gsap/dist/gsap.min.js hyperframes/assets/
$tool check hyperframes --json > quality-control/chart-check.json
$tool snapshot hyperframes --at 0.8,2.28,3.4 -o previews/graph
$tool render hyperframes --format png-sequence --fps 60 --workers 2 --output intermediate/hf
test "$(find intermediate/hf -name 'frame_*.png' | wc -l)" -eq 240
mkdir -p assets/chart
cp intermediate/hf/frame_*.png assets/chart/
