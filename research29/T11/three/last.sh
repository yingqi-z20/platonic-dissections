#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh three/normalize.sh
python3 -B three/packet.py tmp/three/norm.list tmp/three/unique.list
python3 -B three/bands.py tmp/three/degree1.list three/cert/bands.rup tmp/three/bandleft.list
python3 -B three/packet.py tmp/three/bandleft.list tmp/three/last.list
