#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./reach red.out 7 188 53800 0 7504 148 476 < y"$p".out > z"$p".out 2> z"$p".log
  tail -1 z"$p".log
  sha256sum z"$p".out z"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
