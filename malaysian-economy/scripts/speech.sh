set -e
python scripts/speak.py
python scripts/align.py >timeline/cues.txt
ffmpeg -loglevel error -y -i narration/raw.wav -af "atempo=$(cat timeline/rate),aresample=48000" narration/voice.wav
python scripts/captions.py
