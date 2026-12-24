#!/bin/sh
# Builds the reel (sh build.sh; on Windows run it from Git Bash). About 3 to 5 minutes on a laptop CPU.
#
# Own music (sync.js = null, the default):
#   out/reel.mp4                   video + the synthesised music from music.py: post it as is
# Timed to a reference track (after `python sync.py <track>`):
#   REF=<track> sh build.sh
#   out/reel.mp4                   no sound: post it and add the track in the app (Instagram "Use audio"), start at 0:00
#   out/reel-preview.mp4           with the reference audio and a PREVIEW label, only to check the sync: never post it
#   REF=<track> BAKE=1 sh build.sh out/reel.mp4 with the track baked in (only for a track you hold the rights to)
#
# Env: PY=<python with numpy> (default python3, then python)  START=<s> (same --start as sync.py)  NAME=reel  JOBS=2
# Changed one part only? `node render.js 12 14` re-renders just those seconds (render(t) is pure); then run this with SKIP_RENDER=1.
set -e
cd "$(dirname "$0")"
PY="${PY:-$(command -v python3 || command -v python)}"
NAME="${NAME:-reel}"; JOBS="${JOBS:-2}"; START="${START:-0}"
[ -d node_modules/puppeteer-core ] || npm install --no-audit --no-fund
mkdir -p out
SYNCED=$(grep -c 'window.SYNC={' sync.js || true)
FR=$(node render.js info | tail -n 1)                        # frame count; also writes cues.json
echo "frames: $FR  (synced to a track: $([ "$SYNCED" -gt 0 ] && echo yes || echo no))"
if [ -z "$SKIP_RENDER" ]; then
  rm -rf frames; i=1
  while [ "$i" -le "$JOBS" ]; do PART="$i/$JOBS" node render.js > "out/render_$i.log" 2>&1 & i=$((i+1)); done
  wait
fi
[ "$(ls frames | wc -l)" -eq "$FR" ] || { echo "expected $FR frames in frames/, see out/render_*.log"; exit 1; }
if [ "$SYNCED" -gt 0 ] && [ -n "$BAKE" ]; then
  [ -n "$REF" ] || { echo "BAKE=1 needs REF=<track>"; exit 1; }
  ffmpeg -v error -y -framerate 30 -i frames/o_%04d.jpg -ss "$START" -i "$REF" -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "out/$NAME.mp4"
  echo "done: out/$NAME.mp4 (with the track baked in: only for a track you hold the rights to)"
elif [ "$SYNCED" -gt 0 ]; then
  ffmpeg -v error -y -framerate 30 -i frames/o_%04d.jpg -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -movflags +faststart "out/$NAME.mp4"
  if [ -n "$REF" ]; then
    ffmpeg -v error -y -framerate 30 -i frames/o_%04d.jpg -ss "$START" -i "$REF" -map 0:v -map 1:a \
      -vf "drawtext=fontfile=fonts/Poppins-SemiBold.ttf:text='PREVIEW - reference audio - do not post':fontsize=30:fontcolor=white@0.9:box=1:boxcolor=black@0.55:boxborderw=14:x=(w-tw)/2:y=h-120" \
      -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "out/$NAME-preview.mp4"
    echo "done: out/$NAME.mp4 (silent, to post) + out/$NAME-preview.mp4 (check only)"
  else echo "done: out/$NAME.mp4 (silent, to post). Set REF=<track> for a preview with the audio."; fi
else
  "$PY" music.py
  ffmpeg -v error -y -i audio/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 audio/mix.wav
  ffmpeg -v error -y -framerate 30 -i frames/o_%04d.jpg -i audio/mix.wav -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart "out/$NAME.mp4"
  echo "done: out/$NAME.mp4"
fi
