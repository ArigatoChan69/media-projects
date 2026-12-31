#!/bin/bash
set -eo pipefail
mkdir -p checkpoints
echo "$(date -u) start" >>checkpoints/log
for ((i=0;i<3360;i+=300));do
 end=$((i+300)); if ((end>3360));then end=3360;fi
 file=checkpoints/$(printf %04d $i).mp4
 if ! test -s "$file"; then
  for attempt in 1 2;do
   if node scripts/render.mjs $i $end | ffmpeg -y -v error -f rawvideo -pixel_format rgba -s 1080x1920 -framerate 60 -i - -pix_fmt yuv420p -c:v libx264 -preset veryfast -threads 4 -profile:v high -b:v 19M -minrate 19M -maxrate 19M -bufsize 19M -x264-params nal-hrd=cbr -g 120 -f mp4 "$file.tmp" && [ "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$file.tmp")" = "$((end-i))" ];then mv "$file.tmp" "$file";break;fi
  done
  test -s "$file"
  echo "$(date -u) $file" >>checkpoints/log
 fi
done
ls checkpoints/[0-9]*.mp4|sed 's|checkpoints/|file |' >checkpoints/list
