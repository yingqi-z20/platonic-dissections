set -eu
cd "$(dirname "$0")/.."
w=$1;sec=$2
for i in 0 1 2 3;do
 p=tmp/layers/a34_"$i"_"$w"
 if test -s "$p.sol";then continue;fi
 python3 -B phase11/half.py "$i" "$w" >"$p.in"
 tmp/layers/flex "$p.in" "$p" "$sec" "$((21+i))" .26 1.35 18 2 2>"$p.log"
 tail -2 "$p.log"
done
