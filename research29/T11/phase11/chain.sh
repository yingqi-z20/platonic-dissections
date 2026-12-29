#!/bin/sh
# Construct and reverify a square for each requested edge in sequence.
set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/layers tmp/joins
CXX=${CXX:-c++}
"$CXX" -O3 -std=c++17 -DPREFILL phase11/mend.cpp -o tmp/layers/pmend
"$CXX" -O3 -std=c++17 -DPREFILL flex.cpp -o tmp/layers/pflex
solved(){
  file="$1.sol"
  if test -s "$file"; then
    cp "$file" "tmp/joins/e34_${ij}_$w.sol"
    python3 -B phase11/patcheval.py "tmp/joins/e34_${ij}_$w.sol"
    return 0
  fi
  return 1
}
pass(){
  echo "try $ij $w $*"
  tag="$1"; suf="$2"; shift 2
  if ! test -s "$p.$suf.last"; then
    tmp/layers/pmend "$p.in" "$p.$tag" "$p.$suf" "$@" 2>"$p.$suf.log"
  fi
  awk '/^batch/{e=$6+$7;if(best==0||e<best){best=e;record=$0}} END{print record}' "$p.$suf.log"
  if solved "$p.$suf";then return 0;fi
  return 1
}
run(){
  echo "edge $ij"
  f=${ij%?};g=${ij#?}
  w=96;p=tmp/layers/t34_${ij}_$w
  if ! test -s "$p.seed.low";then
    python3 -B phase11/cut.py "$f" "$g" "$w" >"$p.in"
    tmp/layers/pflex "$p.in" "$p.seed" 45 33 .225 1.7 29 2 2>"$p.seed.log"
  fi
  tail -1 "$p.seed.log"
  if solved "$p.seed";then return;fi
  prev=$w;w=138;p=tmp/layers/t34_${ij}_$w
  if ! test -s "$p.warm.low";then
    python3 -B phase11/grow.py "$f" "$g" "$prev" "$w" seed.low >"$p.in"
    tmp/layers/pflex "$p.in" "$p.warm" 65 237 .197 .9 49 2 "$p.start" 2>"$p.warm.log"
  fi
  tail -1 "$p.warm.log"
  if solved "$p.warm"; then return;fi
  if pass warm.low near 115 908 .221 .62 .012 209 13000;then return;fi
  if pass near.best smooth 68 921 .209 .56 .009 385 10500; then return;fi
  prev=$w;w=180;p=tmp/layers/t34_${ij}_$w
  if ! test -s "$p.start" || ! test -s "$p.in";then
    python3 -B phase11/grow.py "$f" "$g" "$prev" "$w" smooth.best >"$p.in"
  fi
  if pass start more 90 761 .212 .41 .011 153 11500; then return;fi
  if pass more.best drift 65 31415 .31 .1 .014 65 36000; then return;fi
  if pass drift.last close 90 663 .194 .56 .01 352 20000; then return;fi
  if pass close.best wide 125 237 .24 .43 .015 670 19000;then return;fi
  echo "unresolved $ij"
}
for ij in "$@"; do run; done
