#!/bin/bash
set -euo pipefail
for p in 2 3 1 0; do
  ./compact red.out 10 183 346000 0 7504 268 977 < ac"$p".out > ad"$p".out 2> ad"$p".log
  tail -1 ad"$p".log
  shasum -a 256 ad"$p".out
done
date -u
