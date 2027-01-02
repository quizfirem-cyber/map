#!/bin/bash
# people/build.sh <python with bpy, scikit-image> <empty work folder>: downloads the free CC0 MakeHuman assets and rebuilds the animated devotees, or with a third argument "neel" or "asva" the cast of the Neelakantha or Ashwatthama video, into people/*.blend
set -e; PY=$(realpath -s "$1"); mkdir -p "$2"; export PY WORK=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd); export BLENDER_USER_RESOURCES=$WORK/blres; mkdir -p $WORK/dl/sys $WORK/ch $WORK/blres
H=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
curl -fsSL --retry 8 --retry-all-errors -C - https://extensions.blender.org/download/sha256:$H/add-on-mpfb-v2.0.18.zip -o $WORK/dl/mpfb.zip; echo "$H  $WORK/dl/mpfb.zip" | sha256sum -c -
curl -fsS --retry 8 --retry-all-errors -C - https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip -o $WORK/dl/system.zip; unzip -q -o $WORK/dl/system.zip -d $WORK/dl/sys
cp $HERE/*.py $WORK/ch/; cd $WORK/ch; $PY setup.py > setup.log 2>&1
[ "$3" = asva ] && exec bash $HERE/build_asva.sh "$PY" "$WORK"   # the cast of the Ashwatthama video, limited by CAST
run() { $PY dress.py $1 $2 $(python3 -c "print($3/4)") $WORK/ch/$1_$2-$3.blend > d-$1-$2-$3.log 2>&1 || { echo "failed: $*"; exit 1; }; }; export -f run
if [ "$3" = neel ]; then
  one() { OPENBLAS_NUM_THREADS=1 $PY ${4} $1 $2 $(python3 -c "print($3/4)") $WORK/ch/$1_$2-$3.blend > d-$1-$2-$3.log 2>&1; grep -q "^OK" d-$1-$2-$3.log || { echo "failed: $*"; exit 1; }; }; export -f one
  L=${CAST:-"shiva_drink shiva_bless father_hurt deva_pull asura_pull deva_shield asura_shield deva_pour woman_pray man_pray"}
  printf '%s\n' $L | sed 's/_.*//' | sort -u | xargs -P4 -I{} sh -c '$PY make.py {} > {}.log 2>&1'
  for k in 0 1 2 3 4; do for w in $L; do case $w in man*|woman*) f=dress.py;; *) f=cast.py;; esac; echo ${w/_/ } $k $f; done; done > jobs; awk '$3==0' jobs | sort -u -k1,1 | xargs -P4 -L1 bash -c 'one $0 $1 $2 $3'   # the first pose of each person settles the cloth
  awk '$3==0' jobs | sort -u -k1,1 > first; grep -vxFf first jobs | xargs -P4 -L1 bash -c 'one $0 $1 $2 $3'
  for w in $L; do echo $w; done | xargs -P3 -I{} sh -c '$PY merge.py {} 5 2>&1 | grep -E "MERGED|MISMATCH"; cp people/{}.blend '$HERE/; ls -la $HERE/*.blend; exit
fi
for g in man woman; do $PY make.py $g > $g.log 2>&1; done
printf '%s\n' "man pray 0" "woman pray 0" | xargs -P2 -L1 bash -c 'run $0 $1 $2'
for g in man woman; do for p in pray whisper; do for k in 0 1 2 3 4; do [ $p$k = pray0 ] || echo $g $p $k; done; done; done | xargs -P4 -L1 bash -c 'run $0 $1 $2'
for w in man_pray man_whisper woman_pray woman_whisper; do $PY merge.py $w 5 2>&1 | grep -E "MERGED|MISMATCH"; cp people/$w.blend $HERE/; done
ls -la $HERE/*.blend
