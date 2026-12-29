#!/bin/sh
# Replay from T11/, with c++ and Python 3. No SAT solver needed.
set -eu
mkdir -p tmp/three
c++ -O3 -std=c++17 three/general.cpp -o tmp/three/general
for h in 2 3 4 5 6;do
    for p in 443 632;do
        f=tmp/three/${p}_${h}
        tmp/three/general "$h" "$p" 28 >"$f.list" 2>"$f.log"
        head -1 "$f.log"
        tail -1 "$f.log"
        bound=10
        if test "$h" -eq 6;then bound=12;fi
        python3 -B three/proofs.py verify "$f.list" "three/cert/${p}_${h}.rup" "$bound"
    done
done
