#!/bin/sh
set -eu
pad=$1; shift
for k in "$@";do
  pre=tmp/p${pad}_$k
  python3 -B boards.py e$k "$pad" > "$pre".board
  python3 -B extend.py "$k" 7 tmp/ed"$k".best "$pad" > "$pre".start
  tmp/fl "$pre".board "$pre" 60 396 .198 2.2 36 2 "$pre".start 2>"$pre".log
  tail -3 "$pre".log
done
