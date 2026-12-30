#!/bin/bash
set -euo pipefail
mkdir -p work/tts output checkpoints
setup(){
 test -e node_modules/three || npm ci --ignore-scripts --no-audit --no-fund
 for i in node python3 g++ ffmpeg ffprobe convert; do command -v "$i";done
 cp src/refs.md output/Scientific-References.md
 cp src/check.html work/check.html
}
assets(){
 node src/models.mjs
 convert assets/world.jpg -resize 2048x1024! -depth 8 rgb:work/map.rgb
 bash src/build.sh 960
 mv work/render960 work/master
}
audio(){
 python3 src/restore.py
 python3 src/mix.py
}
final(){
 test -s work/master || assets
 test -s work/mix.m4a || audio
 python3 src/render.py
}
case "$1" in
 setup) setup;;
 assets) assets;;
 audio) audio;;
 benchmark) for w in 960 1280 1600 1920;do bash src/build.sh "$w";for t in 10 40 110 132 220 248 273;do echo "$w / $t";time work/render"$w" $((60*t)) 10 >/dev/null;done;done;;
 preview) test -x work/master || assets; bash src/review.sh 10 22 40 70 110 132 160 190 220 248 273 294;;
 test) test -x work/master || assets; work/master 7650 120 | ffmpeg -v error -y -f rawvideo -pix_fmt yuv420p -s 1920x1080 -framerate 60 -i - -c:v libx264 -preset veryfast -threads 3 -b:v 9M work/motion.mp4;;
 final) final;;
 production) setup;assets;audio;final;cp work/master work/teaser;python3 src/trailer.py;bash src/poster.sh;python3 src/validate.py;;
esac
