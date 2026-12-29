set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/layers/slim
for i in 0 1 2 3;do
 q=tmp/layers/a34_${i}_46
 for w in $(seq 46 85);do
    p=tmp/layers/slim/a34_${i}_$w
    if test ! -s "$p.sol";then
     python3 -B phase11/half.py "$i" "$w" >"$p.in"
     tmp/layers/flex "$p.in" "$p" 0 17 .2 2 30 2 "tmp/layers/a34_${i}_85.fst" 2>"$p.log"
    fi
    if test -s "$p.sol";then echo "axis $i width $w";break;fi
 done
done
