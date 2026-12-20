#!/bin/bash
# Replace complete segments or cut on existing closed GOPs to avoid re-encoding retained frames.
set -euo pipefail
for v in "$@"; do
 dir=intermediate/$v-final

 (
 cd "$dir"
 ff(){ ffmpeg -v error -y -nostdin "$@"; }
 ff -ss 2.35 -i 5.mp4 -c copy tail5.mp4
 ff -i 8.mp4 -frames:v 240 -c copy front8.mp4
 ff -ss 2 -i 9.mp4 -c copy tail9.mp4
 join(){ printf "file '%s.mp4'\n" "$1" "$2" > parts.txt
 ff -f concat -safe 0 -i parts.txt -c copy result.mp4
 test "$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of json result.mp4 | python3 -c 'import json,sys;print(json.load(sys.stdin)["streams"][0]["nb_frames"])')" = "$4"
 mv result.mp4 "$3.mp4"
 }
 join 960-1100 tail5 5 420
 join front8 2340-2399 8 300
 join 2400-2519 tail9 9 300
 )
 echo "Revised $v"
done
