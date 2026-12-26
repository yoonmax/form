#!/usr/bin/env bash
# Build the seven-second silent plate. Audio and edit are combined downstream.
set -euo pipefail
cd "$(dirname "$0")"
: "${CXX:=c++}"
"$CXX" -std=c++17 -O3 -ffast-math pressure.cpp -o render
if [[ ! -s ../audio/envelope.txt ]] || [[ $(wc -l < ../audio/envelope.txt) -ne 210 ]]; then
  echo 'Generate the 210-sample RMS envelope with audio/mix.py first.' >&2
  exit 1
fi
clip=".wave-$$.mp4"
raw=".wave-$$.rgb"
trap 'rm -f "$clip" "$raw"' EXIT
python3 frames.py "$raw"
ffmpeg -y -loglevel warning \
    -f rawvideo -pix_fmt rgb24 -s 3840x2160 -framerate 60 -i "$raw" \
    -an -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' \
    -colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv \
    -c:v libx264 -x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709 -threads 5 -preset fast -crf 14 -g 60 -movflags +faststart "$clip"
python3 check.py "$clip"
mv -f "$clip" wave.mp4
