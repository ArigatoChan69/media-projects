set -e
ffmpeg -v error -y -i output/Trailer.mp4 -map 0 -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:sample_aspect_ratio=1/1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart work/tag-trailer.mp4
ffprobe -v error -show_entries stream=color_space,color_transfer,color_primaries,nb_frames,duration work/tag-trailer.mp4
mv work/tag-trailer.mp4 output/Trailer.mp4
