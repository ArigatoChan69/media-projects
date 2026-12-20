#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
for layout in Wide Vertical; do
 node scripts/render.mjs final "$layout" "$1"
done
