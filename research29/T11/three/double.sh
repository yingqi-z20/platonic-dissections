#!/bin/sh
# Two vertex shifts, subgroup orders 4,4,3.
set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/three
${CXX:-c++} -std=c++17 -O3 three/ordered.cpp -o tmp/three/ordered443
tmp/three/ordered443 443 20 >tmp/three/real443.list 2>tmp/three/real443.log
tail -1 tmp/three/real443.log
python3 -B three/angleproof.py tmp/three/real443.list three/cert/real443.rup three/cert/angles443.rup
