#!/usr/bin/env bash
# Rebuild from the prepared edit, without any downloads.
set -euo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export OPENBLAS_NUM_THREADS=1
mkdir -p cache previews output/{videos,subtitles,thumbnails,metadata} assets/{sfx,music,broll} reports
src=source/livestream/livestream.mkv
if [[ ! -r "$src" ]]; then
  printf 'Missing original file %s. See README.md.\n' "$src" >&2
  exit 1
fi
if [[ ! -s cache/dialogue.wav ]]; then
  ffmpeg -loglevel error -y -i "$src" -vn -ac 1 -ar 16000 cache/dialogue.tmp.wav
  mv cache/dialogue.tmp.wav cache/dialogue.wav
fi
python scripts/analyse_candidates.py
python scripts/build_captions.py
node scripts/overlays.mjs "$@"
python scripts/process_audio.py "$@"
python scripts/render.py --sample "$@"
python scripts/render.py "$@"
python scripts/validate.py "$@"
python scripts/package.py
python scripts/listening_review.py
python scripts/playback_check.py
python scripts/audit_set.py
