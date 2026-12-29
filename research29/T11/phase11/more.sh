set -eu
cd "$(dirname "$0")/.."
a=$1;w=$2;n=$3;shift 3
for e in "$@";do
 p=tmp/layers/t34_${e}_$w
 test ! -s "$p.sol" || continue
 python3 -B phase11/grow.py "${e%?}" "${e#?}" "$a" "$w" "${ST:-low}" >"$p.in"
 tmp/layers/flex "$p.in" "$p" "$n" "${SEED:-237}" "${HEAT:-.191}" "${WEIGHT:-2.1}" "${CAP:-42}" 2 "$p.start" 2>"$p.log"
 tail -2 "$p.log"
done
