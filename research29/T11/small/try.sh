set -eu
cd "$(dirname "$0")/.."
tag=$1;in=$2;k=$3
shift 3
p=tmp/small/br_$tag
${CXX:-c++} -O3 -std=c++17 -DWIDE -DREFINED -DLABELS -DINTERVAL -DPROGRESS "$@" small/quick.cpp -o "$p"
time "$p" 2 "$k" <"$in" >"$p.out"
