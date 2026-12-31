set -e
python scripts/mix.py
ffmpeg -loglevel error -y -i soundtrack/mix.wav -af loudnorm=I=-14:TP=-1.6:LRA=8 -ar 48000 -c:a aac -b:a 256k soundtrack/master.m4a
