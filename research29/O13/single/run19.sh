#!/bin/bash
set -euo pipefail
ulimit -t 8200
ulimit -v 5400000
runpart() {
  p=$1
  src=d6$p.in
  j=0
  for v in '4 181 2000 56 82' '5 196 6100 80 180' '6 178 17800 109 264' '8 190 58800 207 705' '9 192 121000 221 750'
  do
    set -- $v
    prefix=d6$p$j
    ./compact red.out "$1" "$2" "$3" 0 7504 "$4" "$5" <"$src" >"$prefix.out" 2>"$prefix.log"
    sha256sum "$prefix.out" "$prefix.log"
    tail -1 "$prefix.log"
    date -u
    j=$((j+1))
    src=$prefix.out
  done
}
for p in 0 1 2 3; do
  runpart "$p" &
  ids[$p]=$!
done
./compact red.out 10 185 249000 0 7504 264 1020 <b514.out >b515.out 2>b515.log
sha256sum b515.out b515.log
tail -1 b515.log
date -u
for p in 0 1 2 3; do wait "${ids[$p]}";done
sha256sum d6??.out d6??.log b515.out b515.log > sums19.sha256
date -u
