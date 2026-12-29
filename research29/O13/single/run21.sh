#!/bin/bash
set -euo pipefail
ulimit -v 5700000
ulimit -t 9500
g++ -O3 -std=c++17 isolate.cpp -o isolate
for p in 0 1 2 3;do
 (
  f=i21_$p
  ./isolate red.out 10 181 290000 0 7504 350 2600 < "$f.in" > "$f.out" 2> "$f.log"
  sha256sum "$f.out" "$f.log"
  tail -1 "$f.log"
  date -u
 ) &
 ids[$p]=$!
done
for p in 0 1 2 3;do wait "${ids[$p]}";done
sha256sum i21_?.out i21_?.log > sums21.sha256
date -u
