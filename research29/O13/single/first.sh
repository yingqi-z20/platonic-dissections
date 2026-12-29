#!/bin/bash
set -euo pipefail
ulimit -t 4000
ulimit -v 2700000
g++ -std=c++17 -O3 sweep.cpp -o sweep
for p in 0 1 2 3; do
  (
  l=$((1876*p))
  r=$((l+1876))
  ./sweep red.out 1 120 100 "$l" "$r" < rays.in > i"$p".part 2> i"$p".log
  ./sweep red.out 2 117 260 "$l" "$r" next < i"$p".part > j"$p".out 2> j"$p".log
  tail -1 j"$p".log
  sha256sum j"$p".out j"$p".log i"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}"; done
date -u
