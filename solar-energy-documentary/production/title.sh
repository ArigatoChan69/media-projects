#!/bin/bash
set -e
cp node_modules/gsap/dist/gsap.min.js motion/title/gsap.min.js
export HYPERFRAMES_BROWSER_PATH=${HYPERFRAMES_BROWSER_PATH:-/usr/bin/chromium} DO_NOT_TRACK=1 HYPERFRAMES_TELEMETRY_DISABLED=1 INSTABOX_HEADLESS=1
export HYPERFRAMES_CACHE_DIR=/var/tmp/sun/hfcache
mkdir -p "$HYPERFRAMES_CACHE_DIR" /var/tmp/sun/title
node_modules/.bin/hyperframes render motion/title --fps 60 --format mov --workers 1 -o "$PWD/motion/intro.mov"
ffmpeg -loglevel error -y -i motion/intro.mov -pix_fmt rgba -start_number 0 /var/tmp/sun/title/%03d.png
