#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p tmp
python3 -B edgecheck.py
python3 -B congruences.py
python3 -B apexcheck.py apex/r38.txt apex/r56.txt.gz
python3 -B tubecheck.py
python3 -B collar.py >tmp/collar.dat
${CXX:-c++} -std=c++17 -O3 collar.cpp -o tmp/collar
${CXX:-c++} -std=c++17 -O3 joincheck.cpp -o tmp/joincheck
tmp/collar tmp/bd 21 <tmp/collar.dat
tmp/joincheck tmp/bd 21 <tmp/collar.dat
${CXX:-c++} -std=c++17 -O3 fill.cpp -o tmp/fill
tmp/fill tmp/ge 256 <tmp/collar.dat
tmp/joincheck tmp/ge 21 <tmp/collar.dat
