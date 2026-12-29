set -eu
cd "$(dirname "$0")/.."
mkdir -p tmp/small
${CXX:-c++} -O3 -std=c++17 small/boards.cpp -o tmp/small/build4
${CXX:-c++} -O3 -std=c++17 small/perm.cpp -o tmp/small/test4
tmp/small/build4 5 >tmp/small/test5.in
test ! -s tmp/small/test5.in
tmp/small/build4 4 >tmp/small/test4.in
test "$(wc -l <tmp/small/test4.in)" -eq 55525
tmp/small/test4 4 3000000 <tmp/small/test4.in >tmp/small/test4.left
test ! -s tmp/small/test4.left
echo "d=4,5 verified"
