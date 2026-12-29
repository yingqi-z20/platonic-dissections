set -eu
cd "$(dirname "$0")/.."
w=$1;n=$2;shift 2
for e in "$@";do
 p=tmp/layers/t34_"$e"_"$w"
 test ! -s "$p.sol" || continue
 test -s "$p.in" || python3 -B phase11/cut.py "${e%?}" "${e#?}" "$w" >"$p.input" && if test -s "$p.input"; then mv "$p.input" "$p.in";fi
 tmp/layers/flex "$p.in" "$p" "$n" "${SEED:-33}" "${HEAT:-.225}" "${WEIGHT:-1.7}" "${CAP:-29}" 2 2>"$p.log"
 tail -2 "$p.log"
done
