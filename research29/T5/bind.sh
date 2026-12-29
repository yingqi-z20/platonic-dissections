#!/bin/sh
# Sequential by default. Use a different, empty destination for a fresh replay.
set -eu
cd "$(dirname "$0")"
dest=${1:-work/bind}
if test "$#" -gt 0; then shift; fi
mkdir -p "$dest"
"${CXX:-c++}" -std=c++17 -O3 -Wall -Wextra ${EXTRA_FLAGS:-} bind.cpp -o "$dest/check"
if test "$#" = 0; then set -- $(seq 0 127); fi
for j in "$@"
do
    if test -f "$dest/$j.ok"; then continue; fi
    if nice -n 12 "$dest/check" "$j" > "$dest/$j.part"; then
        mv "$dest/$j.part" "$dest/$j.ok"
        cat "$dest/$j.ok"
    else
        echo "unfinished $j"
    fi
done
