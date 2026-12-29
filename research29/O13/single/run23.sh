#!/bin/bash
set -euo pipefail
ulimit -v 6300000
ulimit -t 9500
g++ -O3 -std=c++17 shield.cpp -o shield
for p in 0 1 2 3;do
 (
  f=i23_$p
  for b in 0 1; do
    ./shield red.out 8 213 78000 0 7504 128 462 $b < "$f.in" > "$f.$b.out" 2> "$f.$b.log"
    sha256sum "$f.$b.out" "$f.$b.log"
    tail -1 "$f.$b.log"
    date -u
    ./shield red.out 12 236 380000 0 7504 290 994 $b < "$f.$b.out" > "$f.${b}b.out" 2> "$f.${b}b.log"
    sha256sum "$f.${b}b.out" "$f.${b}b.log"
    tail -1 "$f.${b}b.log"
    date -u
  done
 ) &
 ids[$p]=$!
done
for p in 0 1 2 3;do wait "${ids[$p]}";done
sha256sum i23_?*.out i23_?*.log > sums23.sha256
date -u
