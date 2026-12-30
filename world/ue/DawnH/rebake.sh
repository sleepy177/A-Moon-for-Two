#!/usr/bin/env bash
# $1 independent G2-on-F project; $2 G2 Trace directory; $3 fresh scratch directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=$(realpath "$1")
T=$(realpath "$2")
D=$(realpath "$3")
B=$(cd "$(dirname "$0")" && pwd)
mkdir "$D"
cd "$P"
blender_source() {
    blender -b --factory-startup --disable-autoexec --threads 2 --python-exit-code 9 -P "$1" -- "${@:2}"
}
blender_source Tests/MeadowInputs.py "$T/all.csv" "$D/actual.npz"
g++ -std=c++20 -O3 -Wall -Wextra -Werror -fPIC -shared Tests/MeadowField.cpp -o "$D/field.so"
python -B Tests/MeadowField.py "$D/field.so" "$D/actual.npz" "$T/all.csv" "$T/paired.csv" "$D/field.npz"
python -B "$B/bake.py" "$P" "$D" "$D/Understory.json"
cmp Understory.json "$D/Understory.json"
blender_source "$B/edge_check.py" "$P" "$D" "$D/contact.json" --units
