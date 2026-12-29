set -eu
ulimit -t 4800
ulimit -v 1550000
date -u
nice -n 15 g++ -O3 -std=c++17 construct/scan.cpp -o construct/scan
part(){
  nice -n 15 construct/scan "$2" "$3" <construct/common.in >"finite/e$1.in" 2>"finite/e$1.scan"
  sha256sum "finite/e$1.in" "finite/e$1.scan"
  bash finite/even.sh "$1"
}
part 4 4758 5160 & A=$!
part 5 5160 5562 & B=$!
bash finite/even.sh 2 3
part 6 5562 5963
wait $A
wait $B
date -u
