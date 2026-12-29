#!/bin/sh
# A manual single-process launch, only for the T11 vertex experiment.
set -eu
deadline=1798610100
limit=$((deadline-$(date -u +%s)))
if test "$limit" -le 0;then exit 3;fi
v=$1; shift
name=$1;shift
seconds=$1;shift
case "$name" in *[!a-zA-Z0-9_-]*|'') exit 2;; esac
test ! -f "$name.log"
if test "$(awk '/MemAvailable:/{print int($2/1024)}' /proc/meminfo)" -lt 9500;then echo 'low memory';exit 4;fi
if awk '{exit !($1>22)}' /proc/loadavg;then echo 'shared host busy';exit 5;fi
if test "$limit" -gt "$((seconds*2+180))";then limit=$((seconds*2+180));fi
nohup timeout -k 12 "$limit" nice -n 18 ./pressure 549 "$v" 191 "tmp/patches/c$v" "$name" "$seconds" "$@" > "$name.log" 2>&1 </dev/null &
echo "$!" > "$name.pid";echo "started $name timeout process $!"
