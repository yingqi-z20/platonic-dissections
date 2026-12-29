#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
for p in 0 1 2 3; do
  (
  ./clip red.out 6 182 14800 0 7504 78 155 < s"$p".out > t"$p".out 2> t"$p".log
  tail -1 t"$p".log
  sha256sum t"$p".out t"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
