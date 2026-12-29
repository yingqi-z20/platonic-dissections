#!/bin/sh
# All real displacements in orders 6,3,2. Run inside T11/.
set -eu
mkdir -p tmp/three
c++ -std=c++17 -O3 three/ordered.cpp -o tmp/three/ordered
tmp/three/ordered 632 20 >tmp/three/real632.list 2>tmp/three/real632.log
tail -1 tmp/three/real632.log
python3 -B three/orderedproof.py verify tmp/three/real632.list three/cert/real632.rup
