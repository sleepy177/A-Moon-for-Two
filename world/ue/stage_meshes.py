"""Make Z-up FBX copies with identity root rotation for UE import without scene conversion."""
import hashlib
import shutil
import json
from pathlib import Path

import bpy

root = Path(__file__).resolve().parent
output = root / 'ImportArt/Garden'
output.mkdir(parents=True, exist_ok=True)
for item in json.loads((root/'source-art.json').read_text())['assets']:
    source = root / item['file']
    if source.parent.name != 'Garden' or source.suffix != '.fbx':
        continue
    if hashlib.sha256(source.read_bytes()).hexdigest() != item['sha256']:
        raise ValueError(f'Changed input: {source.name}')
    if source.stem == 'Messenger':
        shutil.copyfile(source,output/source.name)
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(source))
    mesh, = [o for o in bpy.context.selected_objects if o.type == 'MESH']
    bpy.context.view_layer.objects.active = mesh
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.export_scene.fbx(filepath=str(output/source.name), use_selection=True,
                             axis_forward='Y', axis_up='Z', bake_anim=False,
                             mesh_smooth_type='FACE')
