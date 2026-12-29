#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
for job in real replay double few last;do
    echo "$job"
    sh "three/$job.sh"
done
python3 -B three/uniform.py tmp/three/u.list >tmp/three/uniform.log
cat tmp/three/uniform.log
cmp tmp/three/uniform.log three/cert/uniform.log
python3 -B three/descent.py >tmp/three/descent.log
cat tmp/three/descent.log
cmp tmp/three/descent.log three/cert/descent.log
