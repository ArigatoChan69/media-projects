export HYPERFRAMES_CACHE_DIR="${HYPERFRAMES_CACHE_DIR:-/var/tmp/solar-hf-$UID}"
mkdir -m 700 -p "$HYPERFRAMES_CACHE_DIR"
export HYPERFRAMES_BROWSER_PATH="$(find -H "$PWD/node_modules/.remotion" -type f -name chrome-headless-shell | head -1)"
export DO_NOT_TRACK=1 HYPERFRAMES_TELEMETRY_DISABLED=1
