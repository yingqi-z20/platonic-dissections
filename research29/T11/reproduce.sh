#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p tmp
python3 -B reroute.py
sh join.sh
sh dense.sh --base-ready
sh border.sh --base-ready >tmp/border-replay.log
cat tmp/border-replay.log
cmp border/check.log tmp/border-replay.log
python3 -B compare.py tmp/border-replay.log
python3 -B pipecheck.py
python3 -B bounds/check.py
python3 -B twelve.py
python3 -B signed/check.py
