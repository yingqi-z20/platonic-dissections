#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p tmp/pieces
for t in "$@";do
  f=$(awk -v t="$t" '$1=="best" && $2==t{print $3}' tmp/batch.log)
  test -f "$f"
  top=${f%.ok}
  r=${top##*_}
  echo "tag $t start $r input $f"
  tmp/polish1 "$t" "$f" "tmp/pieces/u$t" "$r" 5 -162 43 <tmp/collar.dat 2>"tmp/pieces/$t.log"
  tail -1 "tmp/pieces/$t.log"
done
