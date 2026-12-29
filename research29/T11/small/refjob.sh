set -eu
cd "$(dirname "$0")/.."
part=$1;groups=$2;budget=$3
wd=tmp/small
all="$wd/three_p3_2_0.list $wd/three_p3_2_1.list"
awk -v id="$part" -v m="$groups" 'NR%m==id' $all |
  "$wd/ref" 3 "$budget" >"$wd/ref_$part.list" 2>"$wd/ref_$part.err"
