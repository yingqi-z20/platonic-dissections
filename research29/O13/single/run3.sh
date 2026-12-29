#!/bin/bash
set -euo pipefail
ulimit -t 4500
ulimit -v 2700000
for p in 0 1 2 3; do
  (
  awk '$2>=4' l"$p".out > m"$p".input
  ./gate red.out 3 218 2300 0 7504 next < m"$p".input > m"$p".out 2> m"$p".log
  tail -1 m"$p".log
  sha256sum m"$p".out m"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}"; done
date -u
