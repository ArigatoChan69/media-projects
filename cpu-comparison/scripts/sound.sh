set -eo pipefail
.venv/bin/python audio/score.py
ffmpeg -y -hide_banner -i audio/mix.wav -af loudnorm=I=-14:TP=-1.7:LRA=7:print_format=summary -ar 48000 -c:a pcm_s24le audio/master.wav 2>previews/mix.log
