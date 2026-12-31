#!/bin/bash
set -eo pipefail
mkdir -p checkpoints exports previews
if [ "$1" = speech ]; then
 python scripts/speak.py
 python scripts/align.py
 ffmpeg -loglevel error -y -i narration/raw.wav -af "atempo=$(cat timeline/rate),aresample=48000" narration/voice.wav
fi
python scripts/captions.py
python scripts/mix.py
ffmpeg -loglevel error -y -i soundtrack/mix.wav -af loudnorm=I=-14:TP=-1.6:LRA=8 -ar 48000 -c:a aac -b:a 256k soundtrack/master.m4a
node scripts/render.mjs test
node scripts/render.mjs cover
bash scripts/export.sh
python scripts/check.py
