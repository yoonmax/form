#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
for range in ${@:-610-813 1838-2099}; do
    npx remotion render Lettering "../tmp/copy-$range" --frames="$range" --image-format=png --sequence --concurrency=2 --timeout=120000
done
