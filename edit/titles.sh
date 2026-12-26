#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for range in ${@:-305-406 919-1049}; do
    npx remotion render Lettering "../tmp/copy-$range" --frames="$range" --image-format=png --sequence --concurrency=2 --timeout=120000
done
