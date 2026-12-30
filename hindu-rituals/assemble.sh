#!/bin/bash
# [GLOW=1] assemble.sh <name> <clipdir> <audio> <out.mp4>: joins <clipdir>/<shot>.mp4 in script order, enlarges to 1080x1920, adds captions and sound
set -e; cd "$(dirname "$0")"; N=$1 C=$(realpath $2) A=$3 OUT=$4; T=$(mktemp -d)
V="[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.7:5:5:0,fps=24[v]"
# GLOW: full-size renders get a soft bloom round the highlights, gentle contrast and a light vignette instead of sharpening
[ "$GLOW" ] && V="[0]scale=1080:1920:flags=lanczos,fps=24,format=gbrp,split[a][b];[b]scale=270:480,curves=all='0/0 0.55/0 0.85/0.6 1/1',gblur=sigma=9,scale=1080:1920:flags=bicubic,format=gbrp[g];[a][g]blend=all_mode=screen:all_opacity=0.42,curves=all='0/0 0.22/0.19 0.75/0.79 1/1',vignette=PI/5.5,format=yuv420p[v]"
grep -v '^#' scripts/$N-shots.txt | while read s a b; do
  want=$(awk -v a=$a -v b=$b 'BEGIN{print int(b*24+.5)-int(a*24+.5)}'); have=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $C/$s.mp4 </dev/null)
  [ "$want" = "$have" ] || { echo "$s: $have frames, expected $want" >&2; exit 1; }; echo "file '$C/$s.mp4'" >> $T/list; done
node captions.js scripts/$N-captions.txt $T/cap
ffmpeg -nostdin -y -loglevel error -f concat -safe 0 -i $T/list -f concat -i $T/cap/list.txt -i "$A" -filter_complex "$V;[1]fps=24,format=rgba[c];[v][c]overlay=eof_action=pass[o]" -map "[o]" -map 2:a -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest "$OUT"
rm -r $T; ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv "$OUT"
