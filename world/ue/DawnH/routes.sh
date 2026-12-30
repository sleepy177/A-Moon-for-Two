#!/usr/bin/env bash
# Fresh output, same F testers. Remove legacy Paving from the support list only in scratch.
set -euo pipefail
P=$(realpath "$1")
F=$(realpath "$2")
D=$(realpath "$3")
B=$(cd "$(dirname "$0")" && pwd)
mkdir "$D"
cp -a "$P" "$D/project"
P="$D/project"
echo "30f16325b0fc9b8a688029e6d0e040abad4a92bcf57861c61184ca2bd0243848  $P/Tests/ChapterSurfaces.py" | sha256sum -c -
sed -i 's/gs=\["Meadow","Bridge","Paving","WalkablePad"\]/gs=["Meadow","Bridge","WalkablePad"]/' "$P/Tests/ChapterSurfaces.py"
grep -Fq 'gs=["Meadow","Bridge","WalkablePad"]' "$P/Tests/ChapterSurfaces.py"
for name in ContinuousRoute.cc PairedClimb.cpp; do
    g++ -std=c++20 -O2 -Wall -Wextra -Werror -fno-sanitize-recover=all -fsanitize=undefined "$P/Tests/$name" -o "$D/$name.bin"
done
BL=(blender -b --factory-startup --disable-autoexec --threads 2 --python-exit-code 9 -P)
GRADE=(--units --grade "$P/ArtSource/CreekV4/SM_G421_GuardedMeadow.fbx")
"${BL[@]}" "$P/Tests/ChapterWithShafts.py" -- "$D/ContinuousRoute.cc.bin" "$D/all.json" "${GRADE[@]}"
"${BL[@]}" "$P/Tests/PairedClimbQA.py" -- "$D/PairedClimb.cpp.bin" "$D/paired" "${GRADE[@]}"
"${BL[@]}" "$P/Tests/ClimbClearance.py" -- "$D/all.csv" "$D/paired/pair.csv" "$F/Evidence/before.csv" "$D/sweep.json"
python -B "$P/Tests/ClimbV4Clearance.py" "$D/all.csv" "$D/paired/pair.csv" "$D/trees.json"
mkdir -p "$D/base/paired"
cp "$F/Evidence/allD.csv" "$D/base/all.csv"
cp "$F/Evidence/pairD/pair.csv" "$D/base/paired/"
"${BL[@]}" "$B/walk_delta.py" -- "$P" "$D/base" "$D" "$D/contact_delta.json" --units
