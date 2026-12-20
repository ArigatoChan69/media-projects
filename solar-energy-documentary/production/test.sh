#!/bin/bash
set -eo pipefail
bash production/build.sh
time /var/tmp/sun/cahaya 3660 4080 1920 | ffmpeg -hide_banner -y -f rawvideo -pix_fmt yuv420p -s 1920x1080 -r 60 -i - -ss 61 -i audio/mix.flac -t 7 -c:v libx264 -threads 3 -preset veryfast -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k renders/previews/prototype.mp4
