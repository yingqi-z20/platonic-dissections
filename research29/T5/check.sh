#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p work
export PYTHONDONTWRITEBYTECODE=1
python3 -B ../../tetra5/face-hit.py
python3 -B quarter.py
for name in ../../tetra5/inversion.cpp cone.cpp mid.cpp mirror.cpp fixed.cpp
do
    exe=work/$(basename "$name" .cpp)
    "${CXX:-c++}" -Wall -Wextra -std=c++17 -O2 -fsanitize=undefined -fno-sanitize-recover=all "$name" -o "$exe"
    "$exe"
done
