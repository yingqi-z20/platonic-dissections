set -eu
ulimit -t 3600
ulimit -v 1800000
cd ord
nice -n 15 ./screen 3 200 340 <a2.deeper >a3.out
wc -l a3.out
sha256sum a3.out
awk '/^a/{print; n=$3; for(i=0;i<n;i++) {getline; print}; getline; print}' a3.out >a3.cmp
cmp a3.cmp a3.out
