#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" != --base-ready ]; then sh join.sh; fi
mkdir -p tmp/border
${CXX:-c++} -std=c++17 -O3 outer.cpp -o tmp/outer
${CXX:-c++} -std=c++17 -O3 joincheck.cpp -o tmp/joincheck
for t in 10 11 12 13 20 21 22 23 30 31 32 33; do
    read -r tag w r n <"border/$t.flip"
    test "$tag" = "$t" && test "$w" = 5 && test "$r" -ge 31 || exit 1
    tmp/outer play "$t" "tmp/ge$t" "border/$t.flip" "tmp/border/fit$t" "$w" "$r" <tmp/collar.dat 2>"tmp/border/$t.log"
done
tmp/joincheck tmp/border/fit 30 5 <tmp/collar.dat

${CXX:-c++} -std=c++17 -O3 blocked.cpp -o tmp/blocked
tmp/blocked tmp/border/fit
