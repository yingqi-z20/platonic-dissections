set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/layers
cxx=$(command -v c++)
"$cxx" -O3 -std=c++17 cycles/phase.cpp -o tmp/layers/cphase
for p in 11 22 33;do
 tmp/layers/cphase "$p" >"tmp/layers/full$p"
 cmp "tmp/layers/full$p" "cycles/cert/full$p"
done
python3 -B cycles/classify.py
