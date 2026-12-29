#!/bin/sh
# Full serial replay with UB sanitization and a per-shard comparison.
set -eu
cd "$(dirname "$0")"
dst=${1:-work/bind-replay}
mkdir -p "$dst"
shasum -a 256 -c records/bind.sha256
"${CXX:-c++}" -std=c++17 -O2 -Wall -Wextra -fsanitize=undefined -fno-sanitize-recover=all bind.cpp -o "$dst/check"
for j in $(seq 0 127)
do
    if ! test -f "$dst/$j.ok"; then
        "$dst/check" "$j" > "$dst/$j.part"
        mv "$dst/$j.part" "$dst/$j.ok"
    fi
    sed -n "$((j+1))p" bind.log > "$dst/expected"
    diff "$dst/expected" "$dst/$j.ok"
    echo "checked $j"
done
python3 -B bind_audit.py "$dst" > "$dst/replay.log"
diff bind.log "$dst/replay.log"
tail -3 "$dst/replay.log"
echo PASS
