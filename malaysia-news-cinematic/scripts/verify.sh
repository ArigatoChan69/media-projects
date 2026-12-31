#!/bin/bash
set -eo pipefail
for v in Final Clean;do
 f=exports/Malaysia_News_$v.mp4
 ffprobe -v error -select_streams v -show_entries packet=pts -of csv=p=0 "$f" |sort -n|awk '$1!=(NR-1)*256 {bad++} END {print NR, "timestamps, irregular:",bad+0}'
 ffmpeg -v info -nostats -i "$f" -vf 'blackdetect=d=0.016:pix_th=0.04,freezedetect=n=-60dB:d=0.2,scale=180:320' -an -fps_mode passthrough -f framemd5 - 2>previews/$v-full.log |awk -F', ' '!/^#/{if($NF==prev)dup++;prev=$NF;n++} END{print n,"frames, identical neighbours at preview resolution:",dup+0}'
 grep -E 'black_start|freeze_start|Error' previews/$v-full.log || true
done
