#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p edit/public
link_media() { [[ "$1" -ef "$2" ]] || ln -f "$1" "$2"; }
# Hard links keep the mix and simulation plate in one place on disk.
link_media audio/form.wav edit/public/form.wav
link_media wave/wave.mp4 edit/public/wave.mp4
link_media web/node_modules/@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2 edit/public/Manrope.woff2
