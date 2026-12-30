#!/usr/bin/env bash
set -euo pipefail
cd "$1"
exe=$(mktemp)
g++ -std=c++20 -Wall -Werror Tests/RillHazardInputs.cpp -o "$exe"
{
 "$exe" Tests/Rill-FallBoundary-Inputs.txt 1 25
 "$exe" Tests/Rill-Safe-Route-and-Anchor-Inputs.txt 0 3584
 "$exe" Tests/Rill-FL13-North-Positive-Inputs.txt 1 8373
 "$exe" Tests/Rill-FL13-North-Negative-Inputs.txt 0 2794
} | tee SurveyJ/Hazard.log
unlink "$exe"
