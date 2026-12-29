set -eu
cd "$(dirname "$0")/.."
a=$1;w=$2;t=$3;shift 3
for i in "$@";do
 q=tmp/layers/a34_${i}_$a
 p=tmp/layers/a34_${i}_$w
 test ! -s "$p.sol" || continue
 python3 -B phase11/half.py "$i" "$w" >"$p.in"
 cp "$q.best" "$p.fst"
 for j in $(seq "$((a+1))" "$w");do echo '.---.---.------------------' >>"$p.fst";done
 tmp/layers/flex "$p.in" "$p" "$t" "$((212+i))" .19 2.2 30 2 "$p.fst" 2>"$p.log"
 tail -2 "$p.log"
done
