#!/bin/zsh
# Lay a music bed under a rendered VSL. The music ducks under the voice, fades in and out,
# and the final mix lands at -14 LUFS (where Instagram, YouTube and browsers expect it).
# Usage: mix_music.sh <video.mp4> <music.mp3> <out.mp4> [bed_volume=0.28]
V=$1; M=$2; O=$3; BED=${4:-0.28}
[[ -z "$O" ]] && { echo "usage: mix_music.sh <video.mp4> <music> <out.mp4> [bed_volume]"; exit 1; }
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V")
ffmpeg -loglevel error -y -i "$V" -stream_loop -1 -i "$M" -filter_complex "
[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit=2[vo][key];
[1:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:$D,volume=$BED,afade=t=in:d=0.4,afade=t=out:st=$(echo "$D-2.5"|bc):d=2.5[bed];
[bed][key]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=350:makeup=1[duck];
[vo][duck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest "$O" && echo "mixed: $O"
