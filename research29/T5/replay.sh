#!/bin/sh
# Cross-check the local sample and all rows using the extra tests.
set -eu
cd "$(dirname "$0")"
mkdir -p work
patch -s -o work/recheck.cpp half.cpp < half-extra.patch
for app in half work/recheck; do
    c++ -I. -std=c++17 -Wall -Wextra -O2 -fsanitize=undefined -fno-sanitize-recover=all "$app.cpp" -o work/ubsan
    case "$app" in
        half) set -- 0 108 112 114 116 ;;
        *) set -- 115 117 120 122 133 135 138 140 ;;
    esac
    for i in "$@"; do work/ubsan "$i"; done
done >work/replay.log
python3 -B audit.py half.log work/replay.log
