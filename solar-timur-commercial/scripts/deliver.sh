#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p deliverables quality-control
base=deliverables/SolarTimur_Commercial
ff(){ ffmpeg -nostdin -loglevel warning -y "$@"; }
join(){
 local mode=$1
 local dest=$2
 local list="intermediate/$mode-final/sequence.txt"
 for n in {1..9};do test -s "intermediate/$mode-final/$n.mp4" || exit 1; echo "file '$n.mp4'";done > "$list"
 ff -f concat -safe 0 -i "$list" -i assets/audio/mix.wav -map 0:v -map 1:a -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 317k -aac_ms 0 -ac 2 -ar 48000 -movflags +faststart -metadata title="Solar Timur – Let The Sun Pay Your Bills" "$dest"
}
if [[ ${1:-all} != vertical ]];then
 join Wide "${base}_4K_60FPS.mp4"
 cp assets/audio/mix.wav deliverables/SolarTimur_Mix_48k_24bit.wav
 ff -i "${base}_4K_60FPS.mp4" -vf "scale=1920:1080:flags=lanczos,setsar=1" -c:v libx264 -crf 16 -profile:v high -pix_fmt yuv420p -preset veryfast -threads 4 -g 120 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a copy -movflags +faststart "${base}_1080p_60FPS.mp4"
fi
if [[ ${1:-all} != wide ]];then
 join Vertical "${base}_Vertical_1080x1920.mp4"
fi
