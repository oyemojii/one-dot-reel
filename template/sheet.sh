#!/bin/sh
# Tile every shots/t_*.jpg into shots/_sheet.png (6 per row) to look at many moments at once.
cd "$(dirname "$0")/shots" && rm -f _list.txt _sheet.png
n=0; for f in t_*.jpg; do echo "file '$f'" >> _list.txt; echo "duration 1" >> _list.txt; n=$((n+1)); done
[ "$n" -gt 0 ] || { echo "no shots: run node shots.js <times> first"; exit 1; }
rows=$(( (n+5)/6 ))
ffmpeg -v error -y -f concat -safe 0 -i _list.txt -vf "scale=300:-2,tile=6x${rows}:padding=4:color=0x777777" -frames:v 1 _sheet.png
rm -f _list.txt && echo "shots/_sheet.png"
