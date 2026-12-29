#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
g++ -std=c++17 -O3 around.cpp -o around
for p in 0 1 2 3; do
  (
  ./around red.out 4 176 3950 0 7504 80 210 < u"$p".out > v"$p".out 2> v"$p".log
  tail -1 v"$p".log
  sha256sum v"$p".out v"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
