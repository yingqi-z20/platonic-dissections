#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p tmp/dense
${CXX:-c++} -std=c++17 -O3 independent.cpp -o tmp/family2
# First try the most constrained two cases, then do the rest sequentially.
for tag in 11 12 10 13 21 22 23 30 31 32; do
  tmp/family2 "$tag" "tmp/ge$tag" "tmp/dense/d$tag" -65 21 5 2 <tmp/collar.dat 2>"tmp/dense/$tag.log"
  tail -1 "tmp/dense/$tag.log"
done
cmp tmp/ge10 tmp/ge20
cmp tmp/ge13 tmp/ge33
cp tmp/dense/d10.best tmp/dense/d20.best
cp tmp/dense/d13.best tmp/dense/d33.best
