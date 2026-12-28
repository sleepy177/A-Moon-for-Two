import bpy, json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
report={}
for f in sorted((root/'SourceArt').glob('*/*.fbx')):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(f))
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    assert len(meshes)==1, f
    m=meshes[0]
    dims=list(map(lambda d:round(d,4),m.dimensions))
    data=dict(size_m=dims,vertices=len(m.data.vertices))
    report[f.stem]=data
    if f.parent.name=='Travelers':
        rig=m.find_armature()
        action=rig.animation_data.action
        data.update(bones=len(rig.data.bones),frames=list(action.frame_range),shapes=list(m.data.shape_keys.key_blocks.keys()))
        assert data['bones']>=31 and len(data['shapes'])>=4
        assert action.frame_range[1]-action.frame_range[0]>=29
        assert all(v.groups for v in m.data.vertices)
        assert abs(dims[2]-(1.75 if f.stem=='Cedar' else 1.65))<.03
    elif f.stem in ('OpticalRing','StarPlate'):
        assert abs(dims[0]-(.886 if f.stem=='OpticalRing' else 1.06))<.002
        assert abs(dims[2]-dims[0])<.002
        assert all(.0 < poly.area for poly in m.data.polygons)
    elif f.stem=='Meadow':
        assert dims[:2]==[128,160]
    elif f.stem=='Skyway':
        assert abs(min(v.co.y for v in m.data.vertices)-78.135)<.01
assert len(report)==20
(root/'Tests/fbx-results.json').write_text(json.dumps(report,indent=2)+'\n')
