#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" != --base-ready ]; then sh join.sh; fi
mkdir -p tmp/dense
${CXX:-c++} -std=c++17 -O3 familyreplay.cpp -o tmp/familyreplay
${CXX:-c++} -std=c++17 -O3 joincheck.cpp -o tmp/joincheck
for tag in 10 11 12 13 20 21 22 23 30 31 32 33; do
  tmp/familyreplay play "$tag" "tmp/ge$tag" "dense/$tag.flip" "tmp/replay$tag" <tmp/collar.dat 2>"tmp/dense/rebuild$tag.log"
done
tmp/joincheck tmp/replay 21 completeA <tmp/collar.dat
