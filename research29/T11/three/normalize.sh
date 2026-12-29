#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/three
${CXX:-c++} -std=c++17 -O3 three/normalized.cpp -o tmp/three/norm
tmp/three/norm 15 2 1 600 0 >tmp/three/norm.list 2>tmp/three/norm.log
tail -1 tmp/three/norm.log
python3 -B three/param.py tmp/three/norm.list tmp/three/degree
gzip -dc three/cert/norm.list.gz | cmp - tmp/three/norm.list
