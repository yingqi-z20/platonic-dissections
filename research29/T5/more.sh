#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p work
export PYTHONDONTWRITEBYTECODE=1
for name in third third_gap pure bottom inscribe flat halfcone regular regular_a cycle_a nonorbit matched apex last
do
    python3 -B "$name.py" > "work/verified-$name.log"
    diff "$name.log" "work/verified-$name.log"
    tail -1 "work/verified-$name.log"
done
for name in order triad thirdray forced cap width deep attach opposite prism
do
    "${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -fsanitize=undefined -fno-sanitize-recover=all "$name.cpp" -o "work/verified-$name"
    "work/verified-$name" > "work/verified-$name.log"
    diff "$name.log" "work/verified-$name.log"
    cat "work/verified-$name.log"
done
