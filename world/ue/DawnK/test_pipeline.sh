#!/usr/bin/env bash
# Regenerate editor scripts only, without claiming to stage private assets.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$tmp"/ArtSource/{DawnI,DawnJ,DawnK}
cp -R Source MoonGarden.uproject DawnH/{dawn_h.py,Review-Dawn.ps1} "$tmp/"
cd "$tmp"
sha256sum ./dawn_h.py >SHA256SUMS
python "$root/DawnI/integrate.py" .
python "$root/DawnJ/install_j.py" .
python "$root/DawnK/stage_pair.py"
python "$root/DawnK/install.py"
diff -u "$root/DawnK/dawn_k.py" dawn_k.py
python -m compileall -q .
echo 'K editor source regeneration passed'
for test in Tests/Flow Tests/Checkpoint DawnJ/PetalTest; do
    g++ -std=c++20 -Wall -Wextra -Werror "$root/$test.cpp" -o run
    ./run >results
    echo "$test passed ($(wc -l <results) output lines)"
    if [[ $test != Tests/Flow ]]; then tail -1 results; fi
done
python "$root/DawnK/test_current.py" -v
