#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p previews/cache
render_segment(){
 local start=$1 stop=$2
 local dest=previews/cache/$start.mp4
 if [[ -f $dest ]] && [[ $(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$dest") == $((stop-start)) ]];then return;fi
 echo "$(date -u +%T)  $start ... $stop"
 .venv/bin/python src/film.py segment "$start" "$stop" | ffmpeg -nostdin -loglevel error -y -f rawvideo -s 1920x1080 -pix_fmt bgra -r 60 -i - -filter_threads 1 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -map 0:v -c:v libx264 -threads 2 -preset veryfast -profile:v high -crf 17 -g 120 -colorspace bt709 -color_trc bt709 -color_primaries bt709 "$dest.tmp.mp4"
 test "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 "$dest.tmp.mp4")" = "$((stop-start))"
 mv "$dest.tmp.mp4" "$dest"
}
export -f render_segment
seq 0 300 5100 | awk '{print $1,$1+300}' | xargs -P 3 -n2 bash -c 'render_segment "$@"' _
for start in $(seq 0 300 5100);do echo "file '$start.mp4'";done >previews/cache/list
ffmpeg -y -loglevel error -f concat -safe 0 -i previews/cache/list -i audio/master.wav -map 0:v -map 1:a -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -c:a aac -b:a 256k -ar 48000 -ac 2 -metadata title="Intel vs AMD | Beyond the Numbers" -metadata artist="Marzuki" -movflags +faststart output/Intel_vs_AMD_Marzuki_Final.mp4
