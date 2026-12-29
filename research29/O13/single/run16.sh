#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./pole red.out 10 104 70800 0 7504 177 622 < aa"$p".out > ab"$p".out 2> ab"$p".log
  tail -1 ab"$p".log
  sha256sum ab"$p".out ab"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
