"""Blender 4.3.2 authoring and independent FBX readback. No camera renders."""
import bpy
import sys
from pathlib import Path
import json
import hashlib
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from beacon import Shell, PALETTE

folder=Path(sys.argv[-1]).resolve()/'ArtSource/WindSea'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
receipt={}


def export(name,vertices,faces,rgb,slots,uv=None,smooth=False):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    assert not mesh.validate() and all(p.area>1e-10 for p in mesh.polygons)
    materials=sorted(set(slots))
    for key in materials:
        m=bpy.data.materials.get(key) or bpy.data.materials.new(key)
        m.diffuse_color=(*PALETTE.get(key,(.4,.5,.3)),1)
        mesh.materials.append(m)
    # Split only where the actual finish changes. The angular profile stays crisp.
    colors=mesh.color_attributes.new(name='Palette',type='FLOAT_COLOR',domain='CORNER')
    channel=mesh.uv_layers.new(name='SurfaceUV')
    for p,k in zip(mesh.polygons,slots):
        p.material_index=materials.index(k)
        p.use_smooth=smooth
        for j,i in enumerate(p.loop_indices):
            v=mesh.loops[i].vertex_index
            colors.data[i].color=(*rgb[v],1)
            channel.data[i].uv=uv[p.index][j] if uv is not None else vertices[v][:2]
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=folder/(name+'.fbx')
    mesh.calc_loop_triangles()
    count=len(mesh.loop_triangles)
    bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,bake_anim=False,
                             axis_forward='-Y',axis_up='Z',colors_type='SRGB',use_triangles=True,
                             add_leaf_bones=False)
    receipt[name]=dict(triangles=count,slots=materials,
                       bounds=[np.min(vertices,axis=0).tolist(),np.max(vertices,axis=0).tolist()],
                       sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return obj


coast=np.load(folder/'West.npz')
export('WestChalk',coast['v'].tolist(),coast['t'].tolist(),coast['c'],
       ['Chalk']*len(coast['t']),smooth=True)
site=json.loads((folder/'Placement.json').read_text())['site']
for level in (0,1):
    s=Shell(not level).model()
    # Per-loop colour is split by course, never averaged through adjacent blocks.
    verts=[]; faces=[]; rgb=[]; slots=[]
    for face,(finish,value) in zip(s.f,s.finish):
        faces.append(list(range(len(verts),len(verts)+len(face))))
        for index in face:
            x,y,z=s.v[index]
            verts.append((x,y,z))
            patina=1+.031*np.sin(x*2.4+y*3.1+z*.75)
            rgb.append(np.array(PALETTE[finish])*value*patina)
        slots.append('Pane' if finish=='Pane' else 'Lens' if finish=='Lens' else
                     'Metal' if finish in ('Bronze','Iron','Copper') else 'Masonry')
    tower=export('OldLight'+str(level),verts,faces,rgb,slots,s.uv)
    tower.location=(site[0],-site[1],site[2])
    tower.hide_render=bool(level)
    tower.hide_viewport=bool(level)
    tower['lod']=level
# Keep an editable authoring scene, including actual shared botanical meshes.
for m in bpy.data.materials:
    m.use_nodes=True
    nt=m.node_tree
    shader=nt.nodes.get('Principled BSDF')
    pigment=nt.nodes.new('ShaderNodeVertexColor')
    pigment.layer_name='Palette'
    nt.links.new(pigment.outputs['Color'],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value={'Lens':.17,'Metal':.45,'Pane':.08}.get(m.name,.87)
    if m.name=='Metal':
        shader.inputs['Metallic'].default_value=.66
    if m.name=='Pane':
        shader.inputs['Transmission Weight'].default_value=.88
        shader.inputs['IOR'].default_value=1.51
plan=json.loads((folder/'Placement.json').read_text())
glb=folder.parent/'V4/FirstLight_StaticMeshes.glb'
assert hashlib.sha256(glb.read_bytes()).hexdigest()==plan['v4']
before=set(scene.objects)
bpy.ops.import_scene.gltf(filepath=str(glb))
imported=set(scene.objects)-before
plants={o.name:o.data for o in imported if o.type=='MESH'}
layer=bpy.data.collections.new('West coastal plants')
scene.collection.children.link(layer)
for i,row in enumerate(plan['roots']):
    o=bpy.data.objects.new('WestRoot_%04d'%i,plants[row['mesh']])
    layer.objects.link(o)
    x,y,z=row['xyz']
    o.location=(x,-y,z)
    o.rotation_euler.z=np.deg2rad(row['yaw'])
    o.scale=row['scale']
for o in imported:
    bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'WestAuthoring.blend'),compress=True)
for name,r in receipt.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(folder/(name+'.fbx')))
    obj,=bpy.context.selected_objects
    mesh=obj.data
    pts=np.array([obj.matrix_world@v.co for v in mesh.vertices])
    assert len(mesh.polygons)==r['triangles'] and mesh.color_attributes and mesh.uv_layers
    assert set(m.name for m in mesh.materials)==set(r['slots'])
    err=float(np.max(np.abs(np.array([pts.min(0),pts.max(0)])-r['bounds'])))
    assert err<.001 and all(len(p.vertices)==3 and p.area>1e-10 for p in mesh.polygons)
    r['bbox_error_m']=err
    print('READBACK',name,r['triangles'],err)
for file in ('Placement.json','Roots.json','Coast.npz'):
    receipt[file]=hashlib.sha256((folder/file).read_bytes()).hexdigest()
(folder/'Cell.json').write_text(json.dumps(receipt,indent=2))
