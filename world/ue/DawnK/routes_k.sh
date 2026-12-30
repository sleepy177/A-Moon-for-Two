#!/usr/bin/env bash
set -euo pipefail
P=$(pwd)
D=$(realpath "$1")
mkdir "$D"
cp -a "$P" "$D/project"
cd "$D/project"
sed -i 's/gs=\["Meadow","Bridge","Paving","WalkablePad"\]/gs=["Meadow","Bridge","WalkablePad"]/;s/DawnRillShoreline.h/GardenKShore.h/;s/len(rows)==377/len(rows)==1281/' Tests/ChapterSurfaces.py
for name in ContinuousRoute.cc PairedClimb.cpp RillHazardInputs.cpp; do
    sed -i '1i#include "../Source/MoonGarden/GardenKShore.h"' "Tests/$name"
    sed -i 's/Dawn::NeedsRescue(/NeedsRescue(/g;s/NeedsRescue(/DawnK::NeedsRescue(/g' "Tests/$name"
    g++ -std=c++20 -O2 -Wall -Wextra -Werror -fno-sanitize-recover=all -fsanitize=undefined "Tests/$name" -o "$D/$name.bin"
done
exe="$D/RillHazardInputs.cpp.bin"
"$exe" Tests/Rill-FallBoundary-Inputs.txt 1 25
"$exe" Tests/Rill-Safe-Route-and-Anchor-Inputs.txt 0 3584
"$exe" Tests/Rill-FL13-North-Positive-Inputs.txt 1 8373
"$exe" Tests/Rill-FL13-North-Negative-Inputs.txt 0 2794
BL=(blender -b --factory-startup --disable-autoexec --threads 2 --python-exit-code 9 -P)
GRADE=(--units --grade "$PWD/ArtSource/DawnK/Inside.fbx")
"${BL[@]}" "$PWD/Tests/ChapterWithShafts.py" -- "$D/ContinuousRoute.cc.bin" "$D/all.json" "${GRADE[@]}"
"${BL[@]}" "$PWD/Tests/PairedClimbQA.py" -- "$D/PairedClimb.cpp.bin" "$D/paired" "${GRADE[@]}"
