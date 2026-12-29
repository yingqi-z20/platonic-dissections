set -eu
ulimit -t 2400
ulimit -v 1350000
cd finite
for i in "$@"
do
  nice -n 15 ./solve -4 1500 0 <"m$i.in" >"m$i.first" 2>"m$i.log"
  nice -n 15 ./solve -5 2500 1 <"m$i.first" >"m$i.second" 2>"m$i.side"
  nice -n 15 ./solve 12 6000 0 <"m$i.second" >"m$i.out" 2>"m$i.last"
  wc -l "m$i.in" "m$i.first" "m$i.second" "m$i.out"
  sha256sum "m$i.out"
done
