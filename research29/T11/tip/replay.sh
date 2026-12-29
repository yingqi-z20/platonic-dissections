#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
p=tmp/tip/replay
mkdir -p "$p"
CXX=${CXX:-c++}
if test "${1:-}" = --base-ready; then
    cp tmp/collar.dat "$p/collar.dat"
else
    python3 -B collar.py >"$p/collar.dat"
fi
"$CXX" -O3 -std=c++17 -DTIP_WIDTH=146 -DTIP_MEASURE -DTIP_EXPORT joincheck.cpp -o "$p/measure"
"$CXX" -O3 -std=c++17 -DTIP_WIDTH=146 tip/barrier.cpp -o "$p/bound"
for f in base low watch; do
    echo "table $f"
    gzip -dc "tip/cert/$f.gz" >"$p/$f"
    "$p/measure" "$p/$f" 10 2 <"$p/collar.dat" >"$p/$f.report"
    tail -1 "$p/$f.report"
    python3 -B tip/checklines.py tip/cert/lines146.txt "$p/$f.report"
    "$p/bound" 10 "$p/$f" "$p/$f.sets" <"$p/collar.dat"
    python3 -B tip/checkbarrier.py "$p/$f" "$p/$f.sets"
done
