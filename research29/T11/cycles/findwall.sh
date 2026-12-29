set -eu
cd "$(dirname "$0")/.."
code=$1;width=$2;cpu=$3
mkdir -p tmp/layers
${CXX:-c++} -O3 -std=c++17 flex.cpp -o tmp/layers/flex
for i in ${4:-0 1 2 3}; do
 p=tmp/layers/p${code}_${i}_$width
 python3 -B cycles/boards33.py "$code" "$i" "$width" >"$p.in"
 tmp/layers/flex "$p.in" "$p" "$cpu" "$((21+i))" .27 1.2 18 2 2>"$p.log"
 tail -2 "$p.log"
done
