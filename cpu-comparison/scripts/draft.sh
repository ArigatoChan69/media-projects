set -eo pipefail
.venv/bin/python src/film.py draft | ffmpeg -v error -y -f rawvideo -s 960x540 -pix_fmt bgra -r 24 -i - -pix_fmt yuv420p -c:v libx264 -preset ultrafast -crf 16 previews/draft.mp4
ffmpeg -loglevel error -y -i previews/draft.mp4 -vf "select='eq(mod(n,17),9)',scale=480:270,tile=3x6" -frames:v 1 previews/draft.jpg
