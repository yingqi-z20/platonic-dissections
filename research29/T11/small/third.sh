set -eu
cd "$(dirname "$0")/.."
s=$1;part=$2;k=$3;budget=$4
f="tmp/small/${s}.list"
out="tmp/small/three_${s}_${k}_${part}"
awk -v j="$part" -v d="$k" 'NR%d==j' "$f" | tmp/small/quick 3 "$budget" >"$out.list" 2>"$out.err"
