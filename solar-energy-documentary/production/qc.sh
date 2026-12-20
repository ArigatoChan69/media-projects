#!/bin/bash
set -eo pipefail
export PATH=/var/tmp/sun/venv/bin:$PATH
export OPENBLAS_NUM_THREADS=1
python production/verify.py
python production/check_frames.py renders/Solar_Energy_Documentary_1080p60.mp4
python production/sheets.py renders/Solar_Energy_Documentary_1080p60.mp4 final
