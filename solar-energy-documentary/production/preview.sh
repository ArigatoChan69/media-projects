#!/bin/bash
set -eo pipefail
ffmpeg -y -v error -f concat -safe 0 -i /var/tmp/sun/640/list.txt -i audio/mix.flac -i subtitles/malay.srt -i subtitles/english.srt -map 0:v -map 1:a -map 2 -map 3 -c:v copy -c:a aac -b:a 192k -c:s mov_text -metadata:s:s:0 language=msa -metadata:s:s:1 language=eng -disposition:s:0 default -movflags +faststart renders/previews/Review_360p60.mp4
