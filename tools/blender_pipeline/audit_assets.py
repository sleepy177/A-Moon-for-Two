#!/usr/bin/env python3
"""Read-only Blender and GLB asset audit. Run with Blender's bundled Python."""
import argparse, json, os, platform, struct, sys
from pathlib import Path
import bpy

argv = sys.argv
extra = argv[argv.index("--")+1:] if "--" in argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--repo-root", required=True)
parser.add_argument("--output-dir", required=True)
args = parser.parse_args(extra)
root = Path(args.repo_root).resolve()
out = Path(args.output_dir).resolve()
out.mkdir(parents=True, exist_ok=True)

ignored = {".git", ".github", ".venv", "node_modules", "__pycache__", "Saved", "Intermediate", "DerivedDataCache", "Binaries"}
extensions = {".blend", ".fbx", ".glb", ".gltf", ".obj", ".abc", ".usd", ".usda", ".usdc"}
files = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in extensions and not any(x in ignored for x in p.parts)]
inventory = [{"path": str(p.relative_to(root)).replace(os.sep, "/"), "extension": p.suffix.lower(), "bytes": p.stat().st_size} for p in sorted(files)]

def inspect_glb(path):
    with path.open("rb") as f:
        header = f.read(12)
        if len(header) != 12:
            raise ValueError("truncated GLB header")
        magic, version, total_length = struct.unpack("<4sII", header)
        if magic != b"glTF" or version != 2:
            raise ValueError("unsupported GLB header/version")
        if total_length != path.stat().st_size:
            raise ValueError("GLB total length mismatch")
        json_chunk = None
        while f.tell() < total_length:
            chunk_header = f.read(8)
            if len(chunk_header) != 8:
                raise ValueError("truncated chunk header")
            length, kind = struct.unpack("<I4s", chunk_header)
            payload = f.read(length)
            if len(payload) != length:
                raise ValueError("truncated chunk")
            if kind == b"JSON":
                json_chunk = json.loads(payload.rstrip(b"\\x00 "))
        if json_chunk is None:
            raise ValueError("missing JSON chunk")
    meshes = json_chunk.get("meshes", [])
    return {
        "status": "INSPECTED_READ_ONLY",
        "version": version,
        "nodes": len(json_chunk.get("nodes", [])),
        "meshes": len(meshes),
        "materials": len(json_chunk.get("materials", [])),
        "skins": len(json_chunk.get("skins", [])),
        "animations": len(json_chunk.get("animations", [])),
        "accessors": len(json_chunk.get("accessors", [])),
        "mesh_names": [m.get("name") for m in meshes],
        "node_names": [n.get("name") for n in json_chunk.get("nodes", [])],
    }

blend_reports, glb_reports = [], []
for f in files:
    if f.suffix.lower() == ".glb":
        try:
            glb_reports.append({"path": str(f.relative_to(root)).replace(os.sep, "/"), **inspect_glb(f)})
        except Exception as exc:
            glb_reports.append({"path": str(f.relative_to(root)).replace(os.sep, "/"), "status": "ERROR", "error": repr(exc)})
for f in [p for p in files if p.suffix.lower() == ".blend"]:
    try:
        bpy.ops.wm.open_mainfile(filepath=str(f), load_ui=False)
        meshes = [o for o in bpy.data.objects if o.type == "MESH"]
        rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        blend_reports.append({
            "path": str(f.relative_to(root)).replace(os.sep, "/"),
            "status": "INSPECTED_READ_ONLY",
            "object_count": len(bpy.data.objects),
            "meshes": [{"name": o.name, "vertices": len(o.data.vertices), "edges": len(o.data.edges), "polygons": len(o.data.polygons), "material_slots": len(o.material_slots), "uv_layers": len(o.data.uv_layers), "vertex_groups": len(o.vertex_groups), "dimensions": [round(float(v), 5) for v in o.dimensions]} for o in meshes],
            "armatures": [{"name": r.name, "bones": len(r.data.bones), "bone_names": [b.name for b in r.data.bones]} for r in rigs],
            "images": [{"name": i.name, "filepath": i.filepath, "packed": bool(i.packed_file)} for i in bpy.data.images],
        })
    except Exception as exc:
        blend_reports.append({"path": str(f.relative_to(root)).replace(os.sep, "/"), "status": "ERROR", "error": repr(exc)})

errors = any(x["status"] == "ERROR" for x in blend_reports + glb_reports)
status = "NO_SOURCE_ASSETS" if not files else ("AUDIT_ERRORS" if errors else "AUDITED_READ_ONLY")
report = {
    "schema_version": 2,
    "status": status,
    "environment": {"blender_version": bpy.app.version_string, "python_version": sys.version, "platform": platform.platform()},
    "asset_count": len(inventory),
    "assets": inventory,
    "blend_audits": blend_reports,
    "glb_audits": glb_reports,
    "safety": {"source_files_modified": False, "automatic_repairs": False, "exports_performed": False},
    "notes": ["Read-only audit only; no geometry was changed.", "An empty inventory is a missing-input blocker, not a successful character audit."] if not files else ["Visual design conformity, animation deformation, materials and UE5 import require separate acceptance."],
}
(out / "asset-audit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
md = ["# Blender Asset Audit", "", f"- Status: **{status}**", f"- Blender: {bpy.app.version_string}", f"- Assets found: {len(inventory)}", "- Source files modified: **No**", "- Automatic repair/export: **No**", "", "## Inventory"]
if inventory:
    md += ["| File | Type | Bytes |", "|---|---:|---:|"] + [f"| {x['path']} | {x['extension']} | {x['bytes']} |" for x in inventory]
else:
    md.append("No supported 3D source assets were found.")
for g in glb_reports:
    md += ["", f"## GLB: {g['path']}", f"- Status: {g['status']}", f"- Meshes: {g.get('meshes', 'n/a')}", f"- Nodes: {g.get('nodes', 'n/a')}", f"- Materials: {g.get('materials', 'n/a')}", f"- Skins/armatures: {g.get('skins', 'n/a')}", f"- Animations: {g.get('animations', 'n/a')}"]
for b in blend_reports:
    md += ["", f"## Blend: {b['path']}", f"- Status: {b['status']}", f"- Objects: {b.get('object_count', 'n/a')}"]
    for m in b.get("meshes", []):
        md.append(f"- Mesh {m['name']}: {m['vertices']} vertices, {m['polygons']} polygons, {m['uv_layers']} UV layers, {m['vertex_groups']} vertex groups")
(out / "asset-audit.md").write_text("\\n".join(md) + "\\n", encoding="utf-8")
print(json.dumps({"status": status, "asset_count": len(inventory), "blend_count": len(blend_reports), "glb_count": len(glb_reports)}))
