#!/bin/bash
# Run the indicated configurations into a fresh output directory.
set -eu
threads=$1
dest=$2
shift 2
test "$threads" -ge 1 && test "$threads" -le 5
mkdir "$dest"
g++ -Wall -Wextra -O3 -std=c++17 half.cpp -o "$dest/check"
export dest
printf '%s\n' "$@" | xargs -n 1 -P "$threads" bash -c '
    i=$1
    if nice -n 17 "$dest/check" "$i" > "$dest/$i.part"; then
        mv "$dest/$i.part" "$dest/$i.ok"
        cat "$dest/$i.ok"
    else
        echo "unfinished $i"
    fi
' _
