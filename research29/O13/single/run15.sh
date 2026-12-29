#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./reach red.out 8 163 79500 0 7504 182 651 < z"$p".out > aa"$p".out 2> aa"$p".log
  tail -1 aa"$p".log
  sha256sum aa"$p".out aa"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
