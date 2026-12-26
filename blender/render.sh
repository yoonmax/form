#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p tmp delivery edit/public web/public
build() { blender -b --python-exit-code 1 -P blender/film.py; }
clang++ -std=c++17 -O3 -fobjc-arc -framework Metal -framework Foundation blender/metal.mm -o tmp/metal
if [[ "${1:-}" != film ]]; then
    GLB=1 build
    ART=1 METAL_BAKE=1 build
    uv run blender/art.py
fi
METAL_BAKE=1 SAVE=1 WIDTH=3840 SPP=32 build
plate(){
    tmp/metal 3840 16 "$2" | ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgba -s 3840x2160 -framerate 60 -i pipe:0 \
      -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' \
      -colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv \
      -an -c:v libx264 -preset veryfast -crf 12 -threads 6 -g 48 -movflags +faststart "edit/public/$1.mp4"
}
plate opening 1-988
plate return 1353-2100
