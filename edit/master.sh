#!/bin/bash
# Keep the three original Rec.709 plates in YUV, composite only where ink moves.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p delivery web/public
# Reject stale passes before assigning timestamps to individual frames.
check_plate() {
    local info
    info=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,nb_frames -of csv=p=0 "edit/public/$1.mp4")
    if [[ "$info" != "3840,2160,60/1,$2" ]]; then
        echo "Unexpected $1 plate format or length ($info)" >&2
        exit 1
    fi
}
check_plate opening 988
check_plate wave 420
check_plate return 748
ffmpeg -v warning -stats -y -filter_complex_threads 3 \
    -threads 3 -i edit/public/opening.mp4 -threads 3 -i edit/public/wave.mp4 -threads 3 -i edit/public/return.mp4 \
    -threads 2 -framerate 60 -start_number 610 -i 'tmp/copy-610-813/element-%03d.png' \
    -threads 2 -framerate 60 -start_number 1838 -i 'tmp/copy-1838-2099/element-%04d.png' -i edit/public/form.wav \
    -filter_complex '
    [0:v]settb=1/60,setpts=N,fade=in:n=20[a];
    [1:v]settb=1/60,setpts=N[b];
    [2:v]settb=1/60,setpts=N[c];
    [a][b]xfade=transition=fade:duration=0.466666667:offset=16[ab];
    [ab][c]xfade=transition=fade:duration=0.466666667:offset=22.533333333,format=yuv420p[pic];
    [3:v]crop=1120:320:2580:350,format=yuva420p,settb=1/60,setpts=N+610[copy];
    [4:v]crop=1220:640:510:806,format=yuva420p,settb=1/60,setpts=N+1838[end];
    [pic][copy]overlay=x=2580:y=350:eof_action=pass:enable=between(n\,610\,813)[sequence];
    [sequence][end]overlay=x=510:y=806:eof_action=pass:enable=gte(n\,1838)[master]' \
    -map '[master]' -map 5:a -c:v libx264 -preset fast -crf 14 -threads 6 -pix_fmt yuv420p -g 120 \
    -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv \
    -c:a aac -b:a 320k -ar 48000 -movflags +faststart -metadata title='FORM — Sound, refined.' delivery/FORM-4K60.mp4
ffmpeg -loglevel warning -stats -y -threads 4 -i delivery/FORM-4K60.mp4 -vf scale=1920:1080:flags=lanczos \
    -c:v libx264 -threads 6 -preset medium -crf 16 -g 60 -pix_fmt yuv420p -c:a copy -movflags +faststart delivery/FORM-1080p60.mp4
[[ delivery/FORM-1080p60.mp4 -ef web/public/form.mp4 ]] || ln -f delivery/FORM-1080p60.mp4 web/public/form.mp4
(cd web && npm run timeline && npm run build)
