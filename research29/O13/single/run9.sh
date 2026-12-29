#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 2750000
g++ -std=c++17 -O3 power.cpp -o power
for p in 0 1 2 3; do
  (
  ./power red.out 6 193 12600 0 7504 91 212 < t"$p".out > u"$p".out 2> u"$p".log
  tail -1 u"$p".log
  sha256sum u"$p".out u"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1 2 3; do wait "${ids[$p]}";done
date -u
