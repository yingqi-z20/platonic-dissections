set -eu
cd "$(dirname "$0")/.."
w=$1;sec=$2;shift 2
mkdir -p tmp/layers
for e in "$@";do
 i=${e%_*};u=${e#*_};p="tmp/layers/e${e}_${w}"
 test ! -f "$p.sol" || continue
 test -s "$p.in" || python3 -B cycles/edge.py "${i%?}" "${i#?}" "$w" "$u" >"$p.in"
 old=""
 if test -e "$p.best";then old="$p.best";fi
 tmp/layers/flex "$p.in" "$p" "$sec" "${SEED:-62}" "${HEAT:-.20}" "${WEIGHT:-3.2}" "${CAP:-52}" 2 $old 2>"$p.log"
 echo "$p";tail -2 "$p.log"
done
