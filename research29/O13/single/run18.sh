#!/bin/bash
set -euo pipefail
ulimit -t 6400
ulimit -v 5900000
for p in 0 1; do
  (
  ./compact red.out 10 183 346000 0 7504 268 977 < ac"$p".out > ad"$p".out 2> ad"$p".log
  tail -1 ad"$p".log
  sha256sum ad"$p".out ad"$p".log
  ) &
  ids[$p]=$!
done
for p in 0 1; do wait "${ids[$p]}";done
date -u
for p in 2 3; do
  ./compact red.out 10 183 346000 0 7504 268 977 < ac"$p".out > ad"$p".out 2> ad"$p".log
  tail -1 ad"$p".log
  sha256sum ad"$p".out ad"$p".log
done
date -u
