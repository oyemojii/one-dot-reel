#!/bin/sh
# Contact sheets of a finished video: 4 frames per second, 8 s per sheet (row = 2 s), to check the whole reel at a glance.
# Usage: sh contact.sh out/reel.mp4   ->  out/contact_1.png, out/contact_2.png ...
set -e
V="$1"; [ -f "$V" ] || { echo "usage: sh contact.sh <video>"; exit 1; }
D=$(dirname "$V"); B=$(basename "$V" .mp4)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V"); N=$(awk "BEGIN{print int(($DUR+7.999)/8)}")
i=1; while [ "$i" -le "$N" ]; do
  ffmpeg -v error -y -ss $(( (i-1)*8 )) -t 8 -i "$V" -vf "fps=4,scale=240:-2,tile=8x4:padding=4:color=0x777777" -frames:v 1 "$D/${B}_contact_$i.png"
  echo "$D/${B}_contact_$i.png ($(( (i-1)*8 )) to $(( i*8 )) s)"; i=$((i+1))
done
