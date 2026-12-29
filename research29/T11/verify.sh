#!/bin/sh
# Rebuild the checks from the final certificates. No randomized search.
set -eu
cd "$(dirname "$0")"
mkdir -p tmp/verification
run() {
    name=$1
    shift
    echo "checking $name"
    if "$@" >"tmp/verification/$name.log" 2>&1; then
        echo "verified $name"
    else
        tail -20 "tmp/verification/$name.log" >&2
        exit 1
    fi
}
run multi python3 -B multi/check.py
run center python3 -B center/check.py
run hull python3 -B center/verify.py
run signs python3 -B center/checkneg.py
run split python3 -B center/split.py
run network python3 -B center/network.py
run phase11 python3 -B phase11/check.py
run phase11edge python3 -B phase11/patcheval.py
run partial python3 -B phase11/checkpoints.py
run cycles sh cycles/check.sh
run classify sh cycles/classify.sh
run packing sh reproduce.sh
run tip sh tip/replay.sh --base-ready
run three sh three/all.sh
run grid45 sh small/four.sh
run grid3 sh small/three.sh
if test "${1:-}" = --long; then
    run grid2 sh small/two.sh
fi
