#!/bin/bash
# Run from a clean checkout or retain previously rendered scene files to resume.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p assets/{audio,chart} hyperframes/assets intermediate previews quality-control deliverables
export WORKERS=${WORKERS:-2}
export DO_NOT_TRACK=1 HYPERFRAMES_TELEMETRY_DISABLED=1
npm run typecheck
node_modules/.bin/remotion browser ensure
python3 scripts/score.py
python3 scripts/mix.py
bash scripts/graph.sh
bash scripts/queue.sh 1,2,3,4,5,6,7,8,9
bash scripts/deliver.sh
bash scripts/logo.sh
bash scripts/poster.sh
python3 scripts/qc.py deliverables/*.mp4 deliverables/*.mov deliverables/*.wav deliverables/*.png deliverables/Stills/*.png
python3 scripts/sheets.py deliverables/*4K*.mp4 deliverables/*Vertical*.mp4
python3 scripts/audit.py
