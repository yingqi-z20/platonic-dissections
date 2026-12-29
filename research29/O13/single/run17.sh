#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 3800000
for p in 0 1 2 3; do
  (
  ./compact red.out 9 191 162000 0 7504 227 883 < ab"$p".out > ac"$p".out 2> ac"$p".log
  tail -1 ac"$p".log
  sha256sum ac"$p".out ac"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
