#!/usr/bin/env bash
# Build one Dawg from nothing: full-quality renders, phone .glb and the shared light map.
#   scripts/dawgs/make.sh ucup OUT_DIR
set -eu
cd "$(dirname "$0")"; who=$1; out=$2; mkdir -p "$out"
B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
run() { "$B" -b --factory-startup --python-exit-code 1 --python "$@" 2>&1 | grep -E "BUILD|PHONE|IBL|Error|line " | grep -v HIPEW; }
run build.py -- "$who" --out "$out" --k 5 --samples 300
run phone.py -- "$who" --out "$out"
run ibl.py -- "$out"
