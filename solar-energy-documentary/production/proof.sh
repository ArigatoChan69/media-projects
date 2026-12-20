#!/bin/bash
set -e
dir=/var/tmp/sun/proof
mkdir -p $dir
for s in "$@"; do
 /var/tmp/sun/cahaya $((s*60)) $((s*60+1)) 640 "$dir/$s.png"
done
montage $(for i in "$@";do echo "$dir/$i.png";done) -geometry '420x236+2+2' -tile 3x -background '#253044' "$dir/sheet.jpg"
