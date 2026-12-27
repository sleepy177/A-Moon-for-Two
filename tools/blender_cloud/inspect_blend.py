import bpy, json, os, sys
from pathlib import Path

argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
if len(argv)<2:
    raise SystemExit("Usage: inspect_blend.py -- <source.blend> <output_dir>")
src=Path(argv[0]).resolve()
out=Path(argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
if not src.is_file():
    raise SystemExit(f"Blend file not found: {src}")

# Open the supplied source file; do not save it.
bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False)
scene=bpy.context.scene
data={"source":str(src),"blender_version":bpy.app.version_string,"scene":scene.name,
      "objects":[],"materials":[],"images":[]}
for obj in scene.objects:
    row={"name":obj.name,"type":obj.type,"location":list(obj.location),
         "dimensions":list(obj.dimensions),"modifiers":[m.type for m in obj.modifiers]}
    if obj.type=="MESH":
        me=obj.data
        row.update({"vertices":len(me.vertices),"edges":len(me.edges),"polygons":len(me.polygons),
                    "materials":[m.name if m else None for m in me.materials],
                    "uv_layers":[uv.name for uv in me.uv_layers],
                    "vertex_groups":[g.name for g in obj.vertex_groups],
                    "bound_box":[list(v) for v in obj.bound_box]})
    elif obj.type=="ARMATURE":
        row["bones"]=[{"name":b.name,"parent":b.parent.name if b.parent else None,
                       "deform":b.use_deform} for b in obj.data.bones]
    data["objects"].append(row)
for mat in bpy.data.materials:
    data["materials"].append({"name":mat.name,"nodes":mat.use_nodes,
                              "node_count":len(mat.node_tree.nodes) if mat.use_nodes and mat.node_tree else 0})
for img in bpy.data.images:
    data["images"].append({"name":img.name,"filepath":img.filepath,"packed":img.packed_file is not None})
(out/"blend-inspection.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
print(json.dumps({"source":str(src),"objects":len(data["objects"]),"materials":len(data["materials"]),
                  "images":len(data["images"]),"report":str(out/"blend-inspection.json")},indent=2))

# Optional evidence render; keep output separate and do not save the source .blend.
if os.environ.get("BLENDER_AUDIT_RENDER","0")=="1" and scene.camera:
    scene.render.filepath=str(out/"source-preview.png")
    bpy.ops.render.render(write_still=True)
