#!/bin/bash
set -eu
SCALE=1 node scripts/render.mjs proof Thumbnail 0
cp previews/Thumbnail0.png deliverables/SolarTimur_Thumbnail_4K.png
mkdir -p deliverables/Stills
for pair in 156-Bil 663-Matahari 1283-Rumah 1638-Tenaga 2055-Penjimatan 2319-Perkhidmatan 2620-SolarTimur;do
 f=${pair%-*}
 ss=$(python3 -c "print($f/60)")
 ffmpeg -loglevel error -y -ss "$ss" -i deliverables/SolarTimur_Commercial_4K_60FPS.mp4 -frames:v 1 -compression_level 4 "deliverables/Stills/${pair#*-}.png"
done
