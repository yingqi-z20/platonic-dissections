set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/small
${CXX:-c++} -O3 -std=c++17 small/boards.cpp -o tmp/small/boards
${CXX:-c++} -O3 -std=c++17 small/margins.cpp -o tmp/small/margins
for d in 5 4 3 2;do
 tmp/small/boards "$d" >"tmp/small/b$d.list"
 tmp/small/margins "$d" 8 <"tmp/small/b$d.list" >"tmp/small/m$d.list"
done
