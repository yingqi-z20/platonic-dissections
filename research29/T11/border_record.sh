#!/bin/sh
# Recreate a flip file from a matching made by the local search.
set -eu
cd "$(dirname "$0")"
mkdir -p border
${CXX:-c++} -std=c++17 -O3 outer.cpp -o tmp/outer
for t in "$@";do
    case $t in
        10|20) f=tmp/pair10.last;r=43 ;;
        33) f=tmp/pieces/u13.last; r=31 ;;
        *) f=tmp/pieces/u$t.last
           r=$(awk -v t="$t" '$1=="tag"&&$2==t{print $4}' tmp/better.log) ;;
    esac
    tmp/outer record "$t" "tmp/ge$t" "$f" "border/$t.flip" 5 "$r" <tmp/collar.dat
done
