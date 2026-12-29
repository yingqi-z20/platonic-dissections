#!/bin/sh
# Use one CPU. Optional arguments specify the configuration numbers.
set -eu
cd "$(dirname "$0")"
mkdir -p work/half-results
patch -s -o work/half-extra.cpp half.cpp < half-extra.patch
c++ -std=c++17 -Wall -Wextra -O3 half.cpp -o work/half-solve
c++ -std=c++17 -Wall -Wextra -I. -O3 work/half-extra.cpp -o work/half-extra
if [ "$#" = 0 ]; then set -- $(python3 -B -c 'print(*range(144))'); fi
bad=0
for i in "$@"; do
    case "$i" in
        115|117|120|122|133|135|138|140) exe=work/half-extra ;;
        *) exe=work/half-solve ;;
    esac
    target="work/half-results/row-$i"
    if "$exe" "$i" > "$target.part"; then
        mv "$target.part" "$target"
        cat "$target"
    else
        bad=1
        cat "$target.part"
    fi
done
exit "$bad"
