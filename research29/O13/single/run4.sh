#!/bin/bash
set -euo pipefail
ulimit -t 4800
ulimit -v 2600000
g++ -std=c++17 -O3 branch.cpp -o branch
for p in 0 1 2 3; do
  (
  ./branch red.out 3 204 1330 0 7504 22 38 < m"$p".out > n"$p".out 2> n"$p".log
  tail -1 n"$p".log
  sha256sum n"$p".out n"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
