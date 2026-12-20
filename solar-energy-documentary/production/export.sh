#!/bin/bash
set -eo pipefail
export PATH=/var/tmp/sun/venv/bin:$PATH
w=${WIDTH:-1920}; size=1080p60
if [[ $w -eq 3840 ]]; then size=4K60; fi
name="renders/Solar_Energy_Documentary_${size}"
python - <<'PY'
import json
d=json.load(open('data/timeline.json'))
with open('data/chapters.ffmeta','w') as out:
 print(';FFMETADATA1\ntitle=Daripada Cahaya Matahari ke Telefon Anda\ncomment=The Invisible Journey of Solar Energy',file=out)
 for c in d['scenes']:
  print('[CHAPTER]\nTIMEBASE=1/60\nSTART=%d\nEND=%d\ntitle=%s'%(c['first'],c['first']+c['frames'],c['title']),file=out)
PY
python production/captions.py
ffmpeg -v error -nostdin -y -i audio/mix.flac -ar 48000 -c:a aac -b:a 256k -metadata:s:a:0 language=msa /var/tmp/sun/online.m4a
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "/var/tmp/sun/$w/list.txt" -i /var/tmp/sun/online.m4a -i data/chapters.ffmeta -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c copy -metadata:s:a:0 language=msa -video_track_timescale 60000 -movflags +faststart "${name}_Clean.mp4"
ffmpeg -nostdin -v error -y -i "${name}_Clean.mp4" -i audio/mix.flac -i subtitles/malay.srt -i subtitles/english.srt -map 0:v -map 1:a -map 2:s -map 3:s -c:v copy -c:a pcm_s16le -c:s mov_text -metadata:s:a:0 language=msa -metadata:s:s:0 language=msa -metadata:s:s:1 language=eng -disposition:s:0 0 -disposition:s:1 0 -video_track_timescale 60000 -movflags +faststart "renders/masters/Cahaya_${size}.mov"
ffmpeg -nostdin -hide_banner -y -i "${name}_Clean.mp4" -map 0:v -map 0:a -filter_threads 1 -vf ass=subtitles/malay.ass -c:a copy -c:v libx264 -preset veryfast -crf 16 -threads 4 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -video_track_timescale 60000 -movflags +faststart "${name}.mp4" 2>qa/encode.log
