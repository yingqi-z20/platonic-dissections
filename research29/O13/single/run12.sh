#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./reach red.out 6 175 15300 0 7504 100 262 < w"$p".out > x"$p".out 2> x"$p".log
  tail -1 x"$p".log
  sha256sum x"$p".out x"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
