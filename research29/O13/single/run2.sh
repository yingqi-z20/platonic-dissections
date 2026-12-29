#!/bin/bash
set -euo pipefail
ulimit -t 5400
ulimit -v 2700000
g++ -std=c++17 -O3 gate.cpp -o gate
for p in 0 1 2 3; do
  (
  awk '$2>=3' j"$p".out > k"$p".input
  ./gate red.out 2 242 310 0 7504 next < k"$p".input > k"$p".out 2> k"$p".log
  tail -1 k"$p".log
  sha256sum k"$p".out k"$p".log
  ./gate red.out 3 139 610 0 7504 next < k"$p".out > l"$p".out 2> l"$p".log
  tail -1 l"$p".log
  sha256sum l"$p".out l"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}"; done
date -u
