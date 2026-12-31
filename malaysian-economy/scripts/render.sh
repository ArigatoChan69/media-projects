#!/bin/bash
set -e
mkdir -p checkpoints/caps
for attempt in 1 2 3;do
 if node scripts/capture.mjs;then break;fi
done
test -s checkpoints/6300.mp4
ls checkpoints/[0-9]*.mp4|sed 's|checkpoints/|file |' >checkpoints/list
