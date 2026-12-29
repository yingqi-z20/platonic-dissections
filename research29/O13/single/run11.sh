#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
g++ -std=c++17 -O3 reach.cpp -o reach
for p in 0 1 2 3; do
  (
  ./reach red.out 5 190 5850 0 7504 94 252 < v"$p".out > w"$p".out 2> w"$p".log
  tail -1 w"$p".log
  sha256sum w"$p".out w"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
