#!/bin/bash
set -euo pipefail
dst=/var/tmp/sun
for id in "$@";do
 read -r first end < <(python3 -c "import json;c=json.load(open('data/timeline.json'))['scenes'][$id-1];print(c['first'],c['first']+c['frames'])")
 for size in 640 1920;do
  opts=(-preset veryfast -crf 16)
  if [ "$size" = 640 ];then opts=(-preset ultrafast -crf 22);fi
  name=$(printf "%02d.mp4" "$id")
  "$dst/cahaya" "$first" "$end" "$size" | ffmpeg -nostdin -y -v error -f rawvideo -pix_fmt yuv420p -s "${size}x$((size*9/16))" -r 60 -i - -c:v libx264 "${opts[@]}" -threads 3 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -g 120 -video_track_timescale 60000 "$dst/$size/replace.mp4"
  [ "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$dst/$size/replace.mp4")" = "$((end-first))" ]
  mv "$dst/$size/replace.mp4" "$dst/$size/$name"
 done
done
