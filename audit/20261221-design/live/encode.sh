#!/bin/bash
set -euo pipefail
work=${1:?Supply the temporary directory with the four stock clips}
cd "$(dirname "$0")"
opts=(-an -c:v libx264 -preset medium -g 72 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart)
"${PYTHON:-python3}" compose.py "$work" | ffmpeg -loglevel error -y -f rawvideo -pixel_format bgr24 -video_size 1600x1080 -framerate 24 -i - -vf 'scale=out_color_matrix=bt709' "${opts[@]}" -crf 19 "$work/piste-office.mp4"
ffmpeg -loglevel error -y -i "$work/piste-office.mp4" -vf scale=960:648 "${opts[@]}" -crf 20 "$work/piste-office-small.mp4"
ffmpeg -loglevel error -y -i "$work/piste-office.mp4" -frames:v 1 "$work/piste-office.png"
cwebp -quiet -q 88 "$work/piste-office.png" -o "$work/piste-office.webp"
ls -lh "$work"/piste-office*
