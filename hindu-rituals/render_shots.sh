#!/bin/bash
# render_shots.sh <name> <python> <outdir> shot...   Renders full-quality frames, then one near-lossless clip per shot in renders/. Resumable.
set -e; cd "$(dirname "$0")"; N=$1 PY=$2 O=$3; shift 3; export THREADS=1 PCT=${PCT:-75} SAMPLES=${SAMPLES:-12}; mkdir -p $O/f renders
for s in "$@"; do awk -v s=$s '$1==s{print $1, int($3*24+.5)-int($2*24+.5)}' scripts/$N-shots.txt; done > $O/mine
while read s n; do for k in 0 1 2 3; do echo "$s $n $k"; done; done < $O/mine | xargs -P$(nproc) -L1 sh -c "$PY ${N}3d.py \$0 $O/f \$1 \$2 4 >> $O/log 2>&1"
while read s n; do
  have=$(ls $O/f/$s-[0-9][0-9][0-9][0-9].jpg | wc -l); [ $have = $n ] || { echo "$s: $have of $n frames"; exit 1; }
  ffmpeg -nostdin -y -loglevel error -framerate 24 -i $O/f/$s-%04d.jpg -c:v libx264 -crf ${CRF:-10} -preset slow -pix_fmt yuv420p renders/$N-$s.mp4
done < $O/mine
echo "all shots done"; ls -la renders
