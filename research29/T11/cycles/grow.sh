set -eu
cd "$(dirname "$0")/.."
a=$1;w=$2;sec=$3;shift 3
for e in "$@";do
 i=${e%_*};u=${e#*_};p=tmp/layers/e${e}_${w}
 test ! -s "$p.sol" || continue
 python3 -B cycles/grow.py "${i%?}" "${i#?}" "$u" "$a" "$w" "${SOURCE:-best}" >"$p.in"
 tmp/layers/flex "$p.in" "$p" "$sec" "${SEED:-396}" "${HEAT:-.198}" "${WEIGHT:-2.2}" "${CAP:-36}" 2 "$p.start" 2>"$p.log"
 echo "$p";tail -2 "$p.log"
done
