#!/bin/sh
# One thread per process. Work inside an isolated T11 folder.
set -eu
if test "$(date -u +%s)" -ge 1798610100; then echo 'deadline for remote work'; exit 2;fi
n=$1; label=$2; secs=$3; shift 3
case "$label" in *[!a-zA-Z0-9_-]*|'') exit 3;; esac
free -h; uptime
if test "$(awk '/MemAvailable:/{print int($2/1024)}' /proc/meminfo)" -lt 16200;then echo 'low memory';exit 4;fi
if awk '{exit !($1>21)}' /proc/loadavg; then echo 'shared host busy';exit 5;fi
if test -f "$label.log"; then echo 'name already used';exit 6;fi
limit=$((1798610100-$(date -u +%s)))
if test "$limit" -gt "$((secs*3+90))";then limit=$((secs*3+90));fi
nohup timeout -k 15 "$limit" nice -n 15 ./guided "$n" "$label" "$secs" "$@" > "$label.log" 2>&1 </dev/null &
echo "$!" > "$label.pid";echo "started $label under pid $!"
