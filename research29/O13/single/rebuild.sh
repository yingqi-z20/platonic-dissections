#!/bin/bash
set -euo pipefail
ulimit -t 14000
ulimit -v 5800000
export PYTHONDONTWRITEBYTECODE=1
cd single
mkdir -p replay56
python3 -B recheck.py replay56 > replay56/prepare.log 2>&1
sha256sum replay56/red.out
for p in 0 1 2; do
 (
   python3 -B recheck.py replay56 "$p" 3 >replay56/base$p.log 2>&1
   tail -2 replay56/base$p.log
   date -u
 ) &
 ids[$p]=$!
done
for p in 0 1 2; do wait "${ids[$p]}";done
cd replay56
sha256sum base?.out base?.log prepare.log red.out > verify.sha256
date -u
