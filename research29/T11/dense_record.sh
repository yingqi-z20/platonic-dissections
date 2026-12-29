#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p dense
${CXX:-c++} -std=c++17 -O3 familyreplay.cpp -o tmp/familyreplay
for tag in 10 11 12 13 20 21 22 23 30 31 32 33; do
  tmp/familyreplay record "$tag" "tmp/ge$tag" "tmp/dense/d$tag.best" "dense/$tag.flip" <tmp/collar.dat
done
