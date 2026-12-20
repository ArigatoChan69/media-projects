#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p previews output
if [ ! -x .venv/bin/python ];then
 python3 -m venv .venv
 .venv/bin/pip install --only-binary=:all: -r requirements.txt
fi
if [[ ! -f assets/house.png || ! -f assets/clay.png || ! -f assets/wire.json ]]; then
 blender -b -t 3 --python-exit-code 1 -P blender/studio.py
fi
bash scripts/sound.sh
bash scripts/render.sh
bash scripts/finish.sh
