#!/bin/zsh
# Make the web copy of a rendered VSL: small enough for a landing page, starts playing before it
# finishes downloading, and keeps the dark gradients smooth. Also grabs a poster frame.
# Usage: web_encode.sh <in.mp4> <out_basename> [poster_second=2]
I=$1; O=$2; P=${3:-2}
[[ -z "$O" ]] && { echo "usage: web_encode.sh <in.mp4> <out_basename> [poster_second]"; exit 1; }
ffmpeg -loglevel error -y -i "$I" -c:v libx264 -preset slow -crf 22 -profile:v high -pix_fmt yuv420p \
  -x264-params aq-mode=3 -c:a aac -b:a 160k -ac 2 -movflags +faststart "$O.mp4" &&
ffmpeg -loglevel error -y -ss "$P" -i "$I" -frames:v 1 -q:v 3 "$O.jpg" &&
ls -la "$O.mp4" "$O.jpg"
