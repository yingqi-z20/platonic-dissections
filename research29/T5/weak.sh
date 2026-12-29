#!/bin/sh
# The newly required sample relaxation, then replay the older geometric checks.
set -eu
cd "$(dirname "$0")"
mkdir -p work
TMPDIR="$(pwd)/work"
export TMPDIR PYTHONDONTWRITEBYTECODE=1
python3 -B weak.py >work/weak-rerun.log
diff weak.log work/weak-rerun.log
cat work/weak-rerun.log
for test in audit inside same near forced global
do
    python3 -B ../../pairs/verify.py --only "$test"
done
for test in regular hinge braid
do
    python3 -B "../../$test/check.py" > "work/weak-$test.log"
    tail -1 "work/weak-$test.log"
done
