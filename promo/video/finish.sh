#!/usr/bin/env bash
# Puts pictures and music together. usage: bash finish.sh <folder with f0000.jpg ...> <music.mp3> <out.mp4> [seconds to cut from the start of the music]
set -euo pipefail; cd "$(dirname "$0")"; N=$(ls "$1"/f*.jpg | wc -l); D=$(python3 -c "print($N/30)")
[ "$N" = "$(node -e "import('./shots.js').then(m => console.log(m.SHOTS.reduce((a, s) => a + s.n, 0)))" 2>/dev/null)" ] || { echo "pictures are missing: $N"; exit 1; }
ffmpeg -y -v error -framerate 30 -i "$1/f%04d.jpg" -ss "${4:-0}" -i "$2" -t "$D" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -af "loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st=$(python3 -c "print($D-0.4)"):d=0.4" -ar 48000 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -preset medium -crf 18 -profile:v high -c:a aac -b:a 192k -movflags +faststart "$3"
ffprobe -v error -show_entries stream=codec_name,width,height,duration -show_entries format=size -of compact "$3"
