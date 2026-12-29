set -eu
ulimit -t 3600
ulimit -v 1850000
cd ord
d=$1
nice -n 15 ./screen 3 112 32 <"$d.out" >"$d.next"
nice -n 15 ./screen 3 145 100 <"$d.next" >"$d.deeper"
wc -l "$d.out" "$d.next" "$d.deeper"
sha256sum "$d.next" "$d.deeper"
