#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B fraction.py
cd work/fraction
for t in double high half near wide annulus
do
    echo "running $t"
    "${CXX:-c++}" -O3 -std=c++17 -UNDEBUG ${FLAGS-} "$t.cpp" -o "./$t"
    if [ "$t" = half ];then
        ./half --edge > edge-large.log
        diff ../../records/fraction/edge-large.log edge-large.log
        tail -3 edge-large.log
    fi
    "./$t" > "$t.log"
    diff "../../records/fraction/$t.log" "$t.log"
    tail -4 "$t.log"
done
echo PASS
