#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

export TMPDIR="/tmp/remotion-tmp"
mkdir -p "$TMPDIR"

RENDER_FLAGS=(
  --codec=h264
  --audio-codec=aac
  --audio-bitrate=192k
  --crf=20
  --x264-preset=veryfast
  --pixel-format=yuv420p
  --concurrency=3
  --browser-executable=/usr/bin/chromium
  --gl=swiftshader
  --overwrite
)

render_one() {
  local id="$1"
  local comp="Highlight${id}"
  local raw_out="output/${id}_raw.mp4"
  local final_out="output/${id}_highlight.mp4"
  if [[ -f "${final_out}" && $(stat -c%s "${final_out}") -gt 1000000 ]]; then
    echo "=== Skipping ${final_out} (already rendered: $(du -h "${final_out}" | cut -f1)) ==="
    return 0
  fi
  rm -rf "$TMPDIR"/remotion-* "$TMPDIR"/react-motion-* 2>/dev/null || true
  echo "=== Rendering ${comp} -> ${final_out} ==="
  npx remotion render src/index.ts "${comp}" "${raw_out}" "${RENDER_FLAGS[@]}"
  # Guarantee exact 48 kHz AAC audio sample rate & faststart MP4 atom
  ffmpeg -y -i "${raw_out}" -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "${final_out}" >/dev/null 2>&1
  rm -f "${raw_out}"
  rm -rf "$TMPDIR"/remotion-* 2>/dev/null || true
  echo "=== Finished ${final_out} ($(du -h "${final_out}" | cut -f1)) ==="
}

render_one "01"
render_one "02"
render_one "03"
render_one "04"
render_one "05"

echo "=== Rendering 5 high-res 1920x1080 thumbnails ==="
npx remotion still src/index.ts Highlight01 output/01_thumbnail.png --frame=1740 --browser-executable=/usr/bin/chromium --gl=swiftshader
npx remotion still src/index.ts Highlight02 output/02_thumbnail.png --frame=2340 --browser-executable=/usr/bin/chromium --gl=swiftshader
npx remotion still src/index.ts Highlight03 output/03_thumbnail.png --frame=1110 --browser-executable=/usr/bin/chromium --gl=swiftshader
npx remotion still src/index.ts Highlight04 output/04_thumbnail.png --frame=2400 --browser-executable=/usr/bin/chromium --gl=swiftshader
npx remotion still src/index.ts Highlight05 output/05_thumbnail.png --frame=2100 --browser-executable=/usr/bin/chromium --gl=swiftshader

ls -lh output/
df -h /data
