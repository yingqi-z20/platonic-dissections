#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./branch red.out 4 162 2350 0 7504 32 65 < n"$p".out > o"$p".out 2> o"$p".log
  tail -1 o"$p".log
  sha256sum o"$p".out o"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
