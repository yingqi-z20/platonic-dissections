set -eu
cd "$(dirname "$0")/.."
d=$1; budget=$2
tmp/small/perm "$d" "$budget" <"tmp/small/m$d.list" >"tmp/small/p$d.list" 2>"tmp/small/p$d.err"
