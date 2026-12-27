#!/usr/bin/env bash
set -euo pipefail
ROOT="${1:-$PWD}"
OUT="${2:-$ROOT/blender-audit}"
mkdir -p "$OUT"
BLENDER_BIN="${BLENDER_BIN:-blender}"
{
  echo "utc_time=$(date -u +%FT%TZ)"
  echo "commit=$(git -C "$ROOT" rev-parse HEAD 2>/dev/null || echo unknown)"
  "$BLENDER_BIN" --version | head -n 3
  echo "python=$(python3 --version 2>&1)"
  echo "disk=$(df -h "$ROOT" | tail -n 1)"
} > "$OUT/environment.txt"

find "$ROOT" -type f \( -iname '*.blend' -o -iname '*.fbx' -o -iname '*.glb' -o -iname '*.gltf' -o -iname '*.obj' -o -iname '*.abc' -o -iname '*.usd' -o -iname '*.usda' -o -iname '*.usdc' \) -printf '%p\t%s bytes\n' | sort > "$OUT/asset-inventory.tsv"

python3 - "$ROOT" "$OUT" <<'PY'
import json, pathlib, sys, zipfile, hashlib
root, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
rows=[]
for p in root.rglob("*.zip"):
    if any(x in p.parts for x in (".git","node_modules",".venv")): continue
    try:
        with zipfile.ZipFile(p) as z:
            bad=z.testzip()
            rows.append({"path":str(p.relative_to(root)),"valid":bad is None,"bad_member":bad,"members":len(z.infolist()),"bytes":p.stat().st_size})
    except Exception as e:
        rows.append({"path":str(p.relative_to(root)),"valid":False,"error":str(e)})
(out/"zip-audit.json").write_text(json.dumps(rows,indent=2),encoding="utf-8")
print(json.dumps(rows,indent=2))
PY

echo "Asset inventory: $OUT/asset-inventory.tsv"
echo "ZIP audit: $OUT/zip-audit.json"
