#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
g++ -std=c++17 -O3 clip.cpp -o clip
for p in 0 1 2 3; do
  (
  ./clip red.out 5 169 7800 0 7504 52 105 < p"$p".out > s"$p".out 2> s"$p".log
  tail -1 s"$p".log
  sha256sum s"$p".out s"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
