import bpy, json
import numpy as np
from io_scene_fbx import parse_fbx
from pathlib import Path
root=Path(__file__).resolve().parents[1]
report={}

def properties(element):
    return {p.props[0]:p.props[4:] for group in element.elems if group.id==b'Properties70'
            for p in group.elems if p.id==b'P'}

def check_axes(path):
    # Blender would silently convert the old Y-up optics and rotated scenery on read.
    tree,_=parse_fbx.parse(str(path))
    groups={element.id:element for element in tree.elems}
    settings=properties(groups[b'GlobalSettings'])
    assert settings[b'UpAxis']==[2] and settings[b'UpAxisSign']==[1]
    assert settings[b'FrontAxis']==[1] and settings[b'FrontAxisSign']==[-1]
    assert settings[b'UnitScaleFactor']==[1.]
    for node in groups[b'Objects'].elems:
        if node.id==b'Model' and node.props[2] in (b'Mesh',b'Null'):
            rotation=properties(node).get(b'Lcl Rotation',[0,0,0])
            assert max(map(abs,rotation))<.001,(path,rotation)

def positions(mesh):
    result=np.empty(3*len(mesh.data.vertices),dtype=np.float32)
    mesh.data.vertices.foreach_get('co',result)
    matrix=np.array(mesh.matrix_world)
    return result.reshape((-1,3))@matrix[:3,:3].T+matrix[:3,3]

for f in sorted((root/'ImportArt').glob('*/*.fbx')):
    check_axes(f)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(f))
    meshes=[o for o in bpy.data.objects if o.type=='MESH']
    assert len(meshes)==1, f
    m=meshes[0]
    dims=list(map(lambda d:round(d,4),m.dimensions))
    data=dict(size_m=dims,vertices=len(m.data.vertices))
    report[f.stem]=data
    if f.stem in ('StarMote','Messenger'):
        height=.55 if f.stem=='StarMote' else 1.4487
        assert abs(dims[2]-height)<.001 and len(m.data.uv_layers)>0
        if f.stem=='Messenger':
            v=positions(m)
            assert abs(v[:,2].min())<.001
            assert np.linalg.norm(v[:,:2],axis=1).max()<.42
            assert np.linalg.norm(v-[0,-.316,.815],axis=1).min()<.002
        assert [mat.name for mat in m.data.materials]==['MoteCore','MoteFacet','MoteBronze','MotePatina']
        assert all(poly.area>0 for poly in m.data.polygons)
    if f.parent.name=='Travelers':
        rig=m.find_armature()
        action=rig.animation_data.action
        data.update(bones=len(rig.data.bones),frames=list(action.frame_range),shapes=list(m.data.shape_keys.key_blocks.keys()))
        assert all(rig.data.bones.get(bone) for bone in ('hand.L','hand.R'))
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
    if f.parent.name=='Garden':
        staged=positions(m)
        names=[mat.name for mat in m.data.materials]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=str(root/'SourceArt/Garden'/f.name))
        original,=[obj for obj in bpy.data.objects if obj.type=='MESH']
        assert names==[mat.name for mat in original.data.materials],f
        delta=np.abs(staged-positions(original)).max()
        assert delta<.0001,(f,delta)
assert len(report)==22
(root/'Tests/fbx-results.json').write_text(json.dumps(report,indent=2)+'\n')
