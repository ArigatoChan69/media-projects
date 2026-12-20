#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
file=output/Intel_vs_AMD_Marzuki_Final.mp4
.venv/bin/python src/film.py thumb
ffmpeg -y -v error -i output/Intel_vs_AMD_Thumbnail.png -vf scale=960:540 -q:v 3 -frames:v 1 output/poster.jpg
ffmpeg -y -v error -xerror -i "$file" -vf 'fps=30,scale=960:540:flags=lanczos' -c:v libx264 -preset fast -crf 20 -c:a aac -b:a 160k -movflags +faststart output/Intel_vs_AMD_Preview.mp4
.venv/bin/python scripts/player.py
.venv/bin/python scripts/validate.py
