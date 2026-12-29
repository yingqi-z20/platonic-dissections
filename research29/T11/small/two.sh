#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
p=tmp/small/two_check
mkdir -p "$p"
CXX=${CXX:-c++}
"$CXX" -O3 -std=c++17 small/boards.cpp -o "$p/gen"
"$CXX" -O3 -std=c++17 -DWIDE -DREFINED -DLABELS -DINTERVAL -DPROGRESS small/quick.cpp -o "$p/start"
"$CXX" -O3 -std=c++17 -DWIDE -DREFINED -DLABELS -DINTERVAL -DPROGRESS -DEARLY -DCOVER small/quick.cpp -o "$p/finish"
"$p/gen" 2 >"$p/all"
test "$(wc -l <"$p/all")" -eq 531
verify_pass(){
 "$p/$1" 2 "$2" <"$p/$3" >"$p/step$4"
 cmp "$p/step$4" "small/cert/d2step$4.list"
 echo "d=2 pass $4 verified"
}
verify_pass start 125000 all 1
verify_pass start 1300000 step1 2
grep '[134678]' "$p/step2" >"$p/edges"
test "$(wc -l <"$p/edges")" -eq 30
verify_pass finish 13000000 edges 3
verify_pass finish 70000000 step3 4
"$CXX" -O3 -std=c++17 -DWIDE -DREFINED -DLABELS -DINTERVAL -DPROGRESS -DEARLY -DLEADER -DLAYERS small/quick.cpp -o "$p/final"
verify_pass final 500000000 step4 5
