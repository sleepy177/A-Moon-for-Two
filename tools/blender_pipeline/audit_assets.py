#!/usr/bin/env python3
"""Read-only Blender asset audit. Run with Blender's bundled Python."""
import argparse, json, os, platform, sys
from pathlib import Path
import bpy
argv=sys.argv
extra=argv[argv.index("--")+1:] if "--" in argv else []
p=argparse.ArgumentParser()
p.add_argument("--repo-root",required=True); p.add_argument("--output-dir",required=True)
a=p.parse_args(extra); root=Path(a.repo_root).resolve(); out=Path(a.output_dir).resolve(); out.mkdir(parents=True,exist_ok=True)
ignored={".git",".github",".venv","node_modules","__pycache__","Saved","Intermediate","DerivedDataCache","Binaries"}
exts={".blend",".fbx",".glb",".gltf",".obj",".abc",".usd",".usda",".usdc"}
files=[x for x in root.rglob("*") if x.is_file() and x.suffix.lower() in exts and not any(y in ignored for y in x.parts)]
inventory=[{"path":str(x.relative_to(root)).replace(os.sep,"/"),"extension":x.suffix.lower(),"bytes":x.stat().st_size} for x in sorted(files)]
blend_reports=[]
for f in [x for x in files if x.suffix.lower()==".blend"]:
    try:
        bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False)
        meshes=[o for o in bpy.data.objects if o.type=="MESH"]
        rigs=[o for o in bpy.data.objects if o.type=="ARMATURE"]
        blend_reports.append({"path":str(f.relative_to(root)).replace(os.sep,"/"),"status":"INSPECTED_READ_ONLY","object_count":len(bpy.data.objects),
          "meshes":[{"name":o.name,"vertices":len(o.data.vertices),"edges":len(o.data.edges),"polygons":len(o.data.polygons),"material_slots":len(o.material_slots),"uv_layers":len(o.data.uv_layers),"vertex_groups":len(o.vertex_groups),"dimensions":[round(float(v),5) for v in o.dimensions]} for o in meshes],
          "armatures":[{"name":r.name,"bones":len(r.data.bones),"bone_names":[b.name for b in r.data.bones]} for r in rigs],
          "images":[{"name":i.name,"filepath":i.filepath,"packed":bool(i.packed_file)} for i in bpy.data.images]})
    except Exception as e: blend_reports.append({"path":str(f.relative_to(root)),"status":"ERROR","error":repr(e)})
status="NO_SOURCE_ASSETS" if not files else ("AUDIT_ERRORS" if any(x["status"]=="ERROR" for x in blend_reports) else "AUDITED_READ_ONLY")
version=bpy.app.version_string
report={"schema_version":1,"status":status,"environment":{"blender_version":version,"python_version":sys.version,"platform":platform.platform()},
 "asset_count":len(inventory),"assets":inventory,"blend_audits":blend_reports,
 "safety":{"source_files_modified":False,"automatic_repairs":False,"exports_performed":False},
 "notes":["No production source assets were changed.","An empty inventory is a bootstrap blocker, not evidence of a completed character audit."] if not files else ["Audit is read-only; detailed quality thresholds must come from the approved character specification."]}
(out/"asset-audit.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
md=["# Blender Asset Audit","",f"- Status: **{status}**",f"- Blender: {version}",f"- Assets found: {len(inventory)}","- Source files modified: **No**","- Automatic repair/export: **No**","","## Inventory"]
if inventory:
 md += ["| File | Type | Bytes |","|---|---:|---:|"]+[f"| {x['path']} | {x['extension']} | {x['bytes']} |" for x in inventory]
else: md.append("No supported 3D source assets were found.")
for b in blend_reports:
 md += ["",f"## {b['path']}",f"- Status: {b['status']}",f"- Objects: {b.get('object_count','n/a')}"]
 for m in b.get("meshes",[]): md.append(f"- Mesh {m['name']}: {m['vertices']} vertices, {m['polygons']} polygons, {m['uv_layers']} UV layers, {m['vertex_groups']} vertex groups")
(out/"asset-audit.md").write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"status":status,"asset_count":len(inventory),"blend_count":len(blend_reports)}))
