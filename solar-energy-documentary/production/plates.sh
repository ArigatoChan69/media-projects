#!/bin/bash
set -e
for plate in "$@"; do
 if [ ! -s "blender/plates/$plate.png" ]; then
 ${BPY:-/var/tmp/sun/b/bin/python} blender/scripts/sets.py "$plate" > "/var/tmp/sun/$plate.log" 2>&1 || { tail "/var/tmp/sun/$plate.log"; exit 1; }
 tail -1 "/var/tmp/sun/$plate.log"
 fi
done
