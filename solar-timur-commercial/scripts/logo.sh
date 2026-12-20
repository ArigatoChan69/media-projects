#!/bin/bash
set -euo pipefail
node scripts/render.mjs final Alpha 0-239
node scripts/render.mjs final Logo 0-239
ffmpeg -loglevel error -y -i intermediate/Alpha-final/0-239.mov -i assets/audio/sting.wav -c:v copy -bsf:v prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a pcm_s24le -movflags faststart deliverables/SolarTimur_Reveal_Alpha_ProRes4444.mov
ffmpeg -loglevel error -y -i intermediate/Logo-final/0-239.mp4 -i assets/audio/sting.wav -c:v copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags faststart deliverables/SolarTimur_Reveal_1080p60.mp4
