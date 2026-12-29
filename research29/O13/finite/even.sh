set -eu
ulimit -t 2400
ulimit -v 1350000
cd finite
for i in "$@"
do
  nice -n 15 ./even -4 1500 0 <"e$i.in" >"e$i.first" 2>"e$i.log"
  nice -n 15 ./even -5 2500 1 <"e$i.first" >"e$i.second" 2>"e$i.side"
  nice -n 15 ./even 12 6000 0 <"e$i.second" >"e$i.out" 2>"e$i.last"
  wc -l "e$i.in" "e$i.first" "e$i.second" "e$i.out"
  sha256sum "e$i.out"
done
