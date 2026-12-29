#!/bin/sh
set -eu
cd "$(dirname "$0")"
tag=$1
src=$2
base=$3
shift 3
for rule in "$@";do
  w=${rule%_*};r=${rule#*_}
  z=tmp/"$base"_"$rule"
  tmp/shelf "$tag" "$src" "$z" "${SECONDS_PER:-14}" "$r" "$w" 38 22 0 <tmp/collar.dat 2>"$z.run"
  tmp/ports "$tag" "$z.last" "$w" "$r" "$z.ok" <tmp/collar.dat 2>"$z.chk"
  echo "$tag $rule"
  tail -2 "$z.run"
  grep -A1 pending "$z.chk"
  if grep -Eq 'pending [1-9]' "$z.chk"; then exit 3;fi
  src=$z.ok
done
