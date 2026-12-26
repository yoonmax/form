#!/bin/bash
# Keep the three original Rec.709 plates in YUV, composite only where ink moves.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p delivery web/public
ffmpeg -v warning -stats -y -filter_complex_threads 3 \
    -threads 3 -i edit/public/opening.mp4 -threads 3 -i edit/public/wave.mp4 -threads 3 -i edit/public/return.mp4 \
    -threads 2 -framerate 30 -start_number 305 -i 'tmp/copy-305-406/element-%03d.png' \
    -threads 2 -framerate 30 -start_number 919 -i 'tmp/copy-919-1049/element-%04d.png' -i edit/public/form.wav \
    -filter_complex '
    [0:v]settb=1/30,setpts=N,fade=in:n=10[a];
    [1:v]settb=1/30,setpts=N[b];
    [2:v]settb=1/30,setpts=N[c];
    [a][b]xfade=transition=fade:duration=0.466666667:offset=16[ab];
    [ab][c]xfade=transition=fade:duration=0.466666667:offset=22.533333333,format=yuv420p[pic];
    [3:v]crop=1120:320:2580:350,format=yuva420p,settb=1/30,setpts=N+305[copy];
    [4:v]crop=1220:640:510:806,format=yuva420p,settb=1/30,setpts=N+919[end];
    [pic][copy]overlay=x=2580:y=350:eof_action=pass:enable=between(n\,305\,406)[sequence];
    [sequence][end]overlay=x=510:y=806:eof_action=pass:enable=gte(n\,919)[master]' \
    -map '[master]' -map 5:a -c:v libx264 -preset fast -crf 14 -threads 6 -pix_fmt yuv420p -g 60 \
    -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 320k -ar 48000 -movflags +faststart -metadata title='FORM — Sound, refined.' delivery/FORM-4K.mp4
ffmpeg -loglevel warning -stats -y -threads 4 -i delivery/FORM-4K.mp4 -vf scale=1920:1080:flags=lanczos \
    -c:v libx264 -threads 6 -preset fast -crf 16 -g 30 -pix_fmt yuv420p -c:a copy -movflags +faststart web/public/form.mp4
ln -f web/public/form.mp4 delivery/FORM-1080p.mp4
(cd web && npm run timeline && npm run build)
