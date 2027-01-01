#!/usr/bin/env bash
# Authoring only. CWD must be a fresh private J project. Argument = new scratch outside project.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
B=$(cd "$(dirname "$0")" && pwd)
D=$(realpath "$1")
test -f dawn_j.py
test ! -e ArtSource/DawnK
mkdir "$D" "$D/cache" SurveyK
BL=(blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 9 -P)
# Original J scripted walks feed the deterministic ecology mask.
sed '/ClimbClearance/,$d' ToolsDawnJ/routes.sh >"$D/walk.sh"
bash "$D/walk.sh" . . "$D/trace"
g++ -std=c++20 -O3 -shared -fPIC Tests/MeadowField.cpp -o "$D/cache/field.so"
"${BL[@]}" "$B/field.py" -- "$D/trace" "$D/cache"
python "$B/field.py" "$D/trace" "$D/cache"
for script in relief ridge_detail bank channel;do python "$B/$script.py";done
for script in river_fbx export_k rays shoreline gate;do "${BL[@]}" "$B/$script.py" -- "$PWD";done
python "$B/hydro_k.py" .
python "$B/verify_water.py" .
python "$B/growth.py" "$D/cache"
python "$B/stage_pair.py"
python "$B/runtime.py"
python "$B/install.py"
python "$B/turf.py"
python dawn_k.py --offline
python "$B/verify_turf.py" >SurveyK/turf.json
python "$B/check_k.py" . >SurveyK/shaders.json
python "$B/audit.py"
"${BL[@]}" "$B/contacts_k.py" -- "$PWD"
bash "$B/routes_k.sh" "$D/K" | tee SurveyK/routes.log
