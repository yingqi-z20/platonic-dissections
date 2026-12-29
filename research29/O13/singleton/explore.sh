#!/bin/bash
set -eu
for mode in 0 2 1; do
    while ! uptime |awk '{exit ($(NF-2)>19)}';do sleep 25;done
    date -u
    python3 -B setups.py "$mode" l,a0,o1,a2,a3,a,o 4
done
date -u
