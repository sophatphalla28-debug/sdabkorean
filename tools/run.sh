#!/usr/bin/env bash
# Record, and save the finished audio every few minutes, not only at the end.
set -u
cd "$(dirname "$0")/.."
( while sleep "${SAVE_EVERY:-240}"; do env -u MINIMAX_API_KEY -u KIRI_API_KEY bash tools/save.sh || true; done ) & saver=$!
node tools/record.mjs "$@"; code=$?
pkill -P "$saver" sleep 2>/dev/null; kill "$saver" 2>/dev/null; wait "$saver" 2>/dev/null
for i in 1 2 3 4; do env -u MINIMAX_API_KEY -u KIRI_API_KEY bash tools/save.sh && exit $code; sleep 10; done
exit 1
