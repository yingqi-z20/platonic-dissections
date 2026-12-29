#!/bin/sh
set -eu
cd "$(dirname "$0")"
uptime
free -m
cpu=$(nproc)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
echo "logical cpus before restricting threads $cpu"
if ! awk -v n="$cpu" '$1 < n * .7 {exit 0} {exit 1}' /proc/loadavg; then echo busy;exit 3;fi
if ! awk '/MemAvailable/{exit !($2>12000000)}' /proc/meminfo;then echo memory;exit 4;fi
remaining=$(( $(date -ud '2026-12-30 05:50:00' +%s) - $(date -u +%s) ))
if test "$remaining" -lt 60; then exit 5;fi
if test "$remaining" -gt 2600;then remaining=2600;fi
ulimit -v 2800000
ulimit -t 2450
nice -n 18 g++ -O3 -std=c++17 expand.cpp -o expand
timeout "$remaining" nice -n 18 ./expand 18 2 1 540 2 >main.list 2>main.log
tail -1 main.log
wc -l main.list
