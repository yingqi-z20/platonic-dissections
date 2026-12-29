#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
g++ -std=c++17 -O3 deeper.cpp -o deeper
for p in 0 1 2 3; do
  (
  ./deeper red.out 4 233 4200 0 7504 48 102 < o"$p".out > p"$p".out 2> p"$p".log
  tail -1 p"$p".log
  sha256sum p"$p".out p"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
