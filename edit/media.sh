#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p edit/public
# Hard links keep the mix and simulation plate in one place on disk.
ln -f audio/form.wav edit/public/form.wav
ln -f wave/wave.mp4 edit/public/wave.mp4
ln -f web/node_modules/@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2 edit/public/Manrope.woff2
