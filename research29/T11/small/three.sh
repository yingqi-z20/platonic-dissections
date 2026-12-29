set -eu
cd "$(dirname "$0")/.."
p=tmp/small/three
mkdir -p "$p"
${CXX:-c++} -O3 -std=c++17 small/boards.cpp -o "$p/gen"
${CXX:-c++} -O3 -std=c++17 small/quick.cpp -o "$p/first"
${CXX:-c++} -O3 -std=c++17 -DREFINED -DLABELS -DINTERVAL small/quick.cpp -o "$p/second"
"$p/gen" 3 >"$p/all"
test "$(wc -l <"$p/all")" -eq 24213
"$p/first" 3 38000 <"$p/all" >"$p/hard"
"$p/second" 3 6000000 <"$p/hard" >"$p/last"
test ! -s "$p/last"
echo "d=3 verified"
