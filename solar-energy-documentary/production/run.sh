#!/bin/bash
set -eo pipefail
export LAST=${1:-11}
for size in 640 1920; do
 /var/tmp/sun/target/debug/cahaya "$size"
done
