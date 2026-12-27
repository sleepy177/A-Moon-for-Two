#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export WORLD="${WORLD:-/workspace/World}"
: "${B05:=/workspace/A_Moon_for_Two_Assets/production/B02/Travelers_B05.blend}"
test -f "$B05"
if [[ -e "$WORLD/DawnGarden.blend" || -e "$WORLD/ue/MoonGarden.uproject" ]]; then
  echo "Use a new WORLD directory to preserve the existing project." >&2
  exit 1
fi
mkdir -p "$WORLD"/{art,game,proof,ue}
cp -r ue/. "$WORLD/ue/"
export PATH="$PWD/node_modules/.bin:$PATH"
python tools/terrain.py
python tools/diagrams.py
blender -b --factory-startup --python-exit-code 1 -P tools/garden.py > "$WORLD/proof/build.log"
blender -b --disable-autoexec "$B05" --python-exit-code 1 -P tools/scale.py > "$WORLD/proof/scale.log"
esbuild game.js --bundle --minify --outfile="$WORLD/game/bundle.js"
python tools/pack.py
node tools/route.cjs | tee "$WORLD/proof/route.txt"
python tools/check.py | tee "$WORLD/proof/replay.txt"
