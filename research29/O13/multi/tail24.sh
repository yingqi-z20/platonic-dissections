set -eu
for t in 8311 6421 6331; do
 for h in 2 1 0;do
  p="r$h$t"
  python3 -B orbit.py "$h" "$t" 4 0 >"$p.in"
  ./orbit <"$p.in" > "$p.out" 2> "$p.log"
  echo "$p"
  tail -1 "$p.log"
 done
done
