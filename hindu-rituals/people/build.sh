#!/bin/bash
# people/build.sh <python with bpy, scikit-image> <empty work folder>: downloads the free CC0 MakeHuman assets and rebuilds the animated devotees into people/*.blend
set -e; PY=$(realpath -s "$1"); mkdir -p "$2"; export PY WORK=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd); export BLENDER_USER_RESOURCES=$WORK/blres; mkdir -p $WORK/dl/sys $WORK/ch $WORK/blres
H=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
curl -fsSL --retry 8 --retry-all-errors -C - https://extensions.blender.org/download/sha256:$H/add-on-mpfb-v2.0.18.zip -o $WORK/dl/mpfb.zip; echo "$H  $WORK/dl/mpfb.zip" | sha256sum -c -
curl -fsS --retry 8 --retry-all-errors -C - https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip -o $WORK/dl/system.zip; unzip -q -o $WORK/dl/system.zip -d $WORK/dl/sys
cp $HERE/*.py $WORK/ch/; cd $WORK/ch; $PY setup.py > setup.log 2>&1
run() { $PY dress.py $1 $2 $(python3 -c "print($3/4)") $WORK/ch/$1_$2-$3.blend > d-$1-$2-$3.log 2>&1 || { echo "failed: $*"; exit 1; }; }; export -f run
for g in man woman; do $PY make.py $g > $g.log 2>&1; done
printf '%s\n' "man pray 0" "woman pray 0" | xargs -P2 -L1 bash -c 'run $0 $1 $2'
for g in man woman; do for p in pray whisper; do for k in 0 1 2 3 4; do [ $p$k = pray0 ] || echo $g $p $k; done; done; done | xargs -P4 -L1 bash -c 'run $0 $1 $2'
for w in man_pray man_whisper woman_pray woman_whisper; do $PY merge.py $w 5 2>&1 | grep -E "MERGED|MISMATCH"; cp people/$w.blend $HERE/; done
ls -la $HERE/*.blend
