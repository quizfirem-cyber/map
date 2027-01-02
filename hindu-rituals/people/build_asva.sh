#!/bin/bash
# people/build_asva.sh <python> <work folder made by build.sh>: the cast of the Ashwatthama video. Each track has its own number of key poses. CAST="a b" limits it.
PY=$(realpath -s "$1"); export PY WORK=$(realpath "$2") OPENBLAS_NUM_THREADS=1; HERE=$(cd "$(dirname "$0")" && pwd); export BLENDER_USER_RESOURCES=$WORK/blres; cp $HERE/*.py $WORK/ch/; cd $WORK/ch; mkdir -p people
L=${CAST:-"ashwa_wound ashwa_plead ashwa_walk ashwa_strike krishna_curse prince_sleep"}; n() { case $1 in *walk) echo 9;; *) echo 5;; esac; }
for g in $(printf '%s\n' $L | sed 's/_.*//' | sort -u); do [ -f ${g}0.blend ] && [ -z "$REMAKE" ] || echo $g; done | xargs -r -P4 -I{} sh -c '$PY make.py {} > {}.log 2>&1'
one() { case $1 in man|woman) f=dress.py;; *) f=cast.py;; esac; $PY $f $1 $2 $(python3 -c "print($3/($4-1))") $WORK/ch/$1_$2-$3.blend > c-$1-$2-$3.log 2>&1; grep -q "^OK" c-$1-$2-$3.log || { echo "failed: $*"; grep -E "Error|line " c-$1-$2-$3.log | tail -4; }; }; export -f one
for w in $L; do m=$(n $w); for k in ${KEYS:-$(seq 0 $((m-1)))}; do echo ${w/_/ } $k $m; done; done > jobs
awk '$3==0' jobs | sort -u -k1,1 > first; xargs -P4 -L1 bash -c 'one $0 $1 $2 $3' < first; grep -vxFf first jobs | xargs -r -P4 -L1 bash -c 'one $0 $1 $2 $3'
[ -n "$KEYS" ] || for w in $L; do echo $w $(n $w); done | xargs -P4 -L1 sh -c '$PY merge.py $0 $1 2>&1 | grep -E "MERGED|MISMATCH"; cp people/$0.blend '$HERE/
