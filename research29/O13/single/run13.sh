#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./reach red.out 7 169 31300 0 7504 123 325 < x"$p".out > y"$p".out 2> y"$p".log
  tail -1 y"$p".log
  sha256sum y"$p".out y"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
