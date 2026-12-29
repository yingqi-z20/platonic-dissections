#!/bin/bash
set -euo pipefail
ulimit -v 6100000
ulimit -t 9500
g++ -O3 -std=c++17 middle.cpp -o middle
for p in 0 1 2 3;do
 (
  f=i22_$p
  ./middle red.out 9 200 87600 0 7504 123 450 < "$f.in" > "$f.out" 2> "$f.log"
  sha256sum "$f.out" "$f.log"
  tail -1 "$f.log"
  date -u
  ./middle red.out 11 221 349000 0 7504 295 990 < "$f.out" > "$f.2.out" 2> "$f.2.log"
  sha256sum "$f.2.out" "$f.2.log"
  tail -1 "$f.2.log"
  date -u
 ) &
 ids[$p]=$!
done
for p in 0 1 2 3;do wait "${ids[$p]}";done
sha256sum i22_?*.out i22_?*.log > sums22.sha256
date -u
