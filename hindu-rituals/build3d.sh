#!/bin/bash
# build3d.sh <name> <voice.mp3> <outdir> <step> [python]   env: PCT SAMPLES JOBS. Finished frames are kept, so it can resume.
set -e; cd "$(dirname "$0")"; N=$1 A=$2 O=$3 ST=$4 PY=${5:-python3}; export THREADS=1; mkdir -p $O/f
grep -v '^#' scripts/$N-shots.txt | awk '{a=int($2*24+.5); b=int($3*24+.5); print $1,b-a,a}' > $O/shots
# two interleaved workers per shot keep all cores busy
while read s n a; do echo "$s $n 0"; echo "$s $n $ST"; done < $O/shots | xargs -P${JOBS:-4} -L1 sh -c "$PY ${N}3d.py \$0 $O/f \$1 \$2 $((ST*2)) >> $O/log 2>&1"
rm -rf $O/seq; mkdir $O/seq; k=0
while read s n a; do for ((i=0;i<n;i+=ST)); do ln -s ../f/$s-$(printf %04d $i).jpg $O/seq/$(printf %05d $k).jpg; k=$((k+1)); done; done < $O/shots
node captions.js scripts/$N-captions.txt $O/cap
ffmpeg -y -loglevel error -framerate 24/$ST -i $O/seq/%05d.jpg -f concat -i $O/cap/list.txt -i "$A" -filter_complex "[0]scale=1080:1920:flags=lanczos,fps=24[v];[1]fps=24,format=rgba[c];[v][c]overlay=eof_action=pass[o]" -map "[o]" -map 2:a -c:v libx264 -crf 19 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest $O/$N.mp4
echo done $k frames
