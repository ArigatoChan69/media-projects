#!/bin/bash
set -eo pipefail
if [ "$1" != stream ]; then bash scripts/render.sh; fi
mkdir -p checkpoints/caps
for ((i=0;i<6600;i+=300));do
 file=checkpoints/$(printf %04d $i).mp4
 for ((j=0;j<120;j++)); do if test -s "$file";then break;fi;sleep 1;done
 name=$(basename "$file")
 off=$((10#${name%.mp4}/60))
 target=checkpoints/caps/$name
 if ! test -s "$target"; then
 ffmpeg -y -loglevel error -i "$file" -vf "setpts=PTS+$off/TB,ass=subtitles/mobile.ass:fontsdir=assets,setpts=PTS-$off/TB" -c:v libx264 -threads 2 -pix_fmt yuv420p -preset veryfast -profile:v high -b:v 21M -minrate 21M -maxrate 21M -bufsize 21M -x264-params nal-hrd=cbr -g 120 -f mp4 "$target.tmp"
 mv "$target.tmp" "$target"
 echo "$(date -u) $target" >>checkpoints/encode.log
 fi
done
ls checkpoints/[0-9]*.mp4 |sed "s|checkpoints/|file |" > checkpoints/list
awk '{print;print "duration " 5}' checkpoints/list > checkpoints/caps/list
for version in Final Clean;do
 dir=checkpoints
 if [ "$version" = Final ];then dir=checkpoints/caps;fi
 ffmpeg -loglevel error -y -f concat -safe 0 -i "$dir/list" -i soundtrack/master.m4a -map 0:v -map 1:a -c copy -movflags +faststart exports/Malaysian_Economy_$version.mp4
done
date -u >> checkpoints/log
