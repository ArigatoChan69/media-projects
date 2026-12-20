#!/bin/bash
set -e
src=renders/Solar_Energy_Documentary_1080p60_Clean.mp4
for v in 13.1_01_Sun 35_02_Earth 68.4_03_Farm 147.2_04_Induction 298_05_Light;do
 ffmpeg -v error -threads 2 -y -ss "${v%%_*}" -i "$src" -frames:v 1 -update 1 -c:v png -threads 1 "renders/thumbnails/${v#*_}.png"
done
montage renders/thumbnails/*.png -tile 2x -geometry 512x288+3+3 -background '#101419' qa/thumbnails.jpg
