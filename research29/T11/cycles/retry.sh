set -eu
cd "$(dirname "$0")/.."
code=$1;width=$2;cpu=$3
for i in ${4:-0 1 2 3}; do
 p=tmp/layers/p${code}_${i}_$width
 if test -e "$p.sol";then continue;fi
 test -s "$p.in" || python3 -B cycles/boards33.py "$code" "$i" "$width" >"$p.in"
 for h in .20 .16 .23;do
  old=""
  if test -e "$p.best";then old="$p.best";fi
  tmp/layers/flex "$p.in" "$p" "$cpu" "$((181+i))" "$h" 3.2 61 2 $old 2>"$p.$h.log"
  tail -1 "$p.$h.log"
  if test -e "$p.sol";then break;fi
 done
done
