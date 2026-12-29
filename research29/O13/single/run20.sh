#!/bin/bash
set -euo pipefail
ulimit -t 9500
ulimit -v 5500000
do5(){
  src=k50.in
  j=0
  for v in '4 181 2000 56 82' '5 196 6100 80 180' '6 178 17800 109 264' '8 190 58800 207 705' '9 192 121000 221 750' '10 185 249000 264 1020'
  do
    set -- $v
    base=k50$j
    ./compact red.out "$1" "$2" "$3" 0 7504 "$4" "$5" <"$src" >"$base.out" 2>"$base.log"
    sha256sum "$base.out" "$base.log"
    tail -1 "$base.log"
    date -u
    j=$((j+1))
    src=$base.out
  done
}
for p in 0 1 2 3; do
 (
  ./compact red.out 10 185 249000 0 7504 264 1020 <k6"$p".in >k6"$p"5.out 2>k6"$p"5.log
  sha256sum k6"$p"5.out k6"$p"5.log
  tail -1 k6"$p"5.log
  date -u
 ) &
 ids[$p]=$!
done
do5
for p in 0 1 2 3; do wait "${ids[$p]}";done
sha256sum k50?.out k50?.log k6?5.out k6?5.log > sums20.sha256
date -u
