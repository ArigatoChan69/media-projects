#!/bin/bash
# Resume by chapter. Run in the project root. The pre-rendered title, plates, speech and mix are included.
set -euo pipefail
mkdir -p /var/tmp/sun/title renders/{masters,previews,thumbnails} qa
export CARGO_TARGET_DIR=/var/tmp/sun/target PATH=/var/tmp/sun/venv/bin:$PATH
cargo run --locked
node motion/curves.mjs
if [[ ! -s motion/intro.mov ]];then
 bash production/title.sh
else
 ffmpeg -loglevel error -y -i motion/intro.mov -pix_fmt rgba -start_number 0 /var/tmp/sun/title/%03d.png
fi
if [[ ! -s audio/mix.flac ]];then
 python production/sound.py
 bash production/mix.sh
fi
python production/captions.py
bash production/build.sh
bash production/run.sh
bash production/preview.sh
bash production/export.sh
bash production/thumbs.sh
bash production/qc.sh
