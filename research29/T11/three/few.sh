#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/three
${CXX:-c++} -O3 -std=c++17 three/few.cpp -o tmp/three/few
tmp/three/few 50 7 >tmp/three/few.list 2>tmp/three/few.log
tail -1 tmp/three/few.log
python3 -B three/oneproof.py verify tmp/three/few.list three/cert/few.rup
