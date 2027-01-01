import sys,bpy,numpy as np,json,hashlib
from pathlib import Path
o=Path(sys.argv[-1])/'ArtSource/DawnK'
names=('Wide',) if '--ridge-only' in sys.argv else ('Inside','Wide','CloudBank')
tiles=json.loads((o/'registration.json' if len(names)==1 else o.parent/'DawnJ/registration.json').read_text())['tiles']
for name in names:
    d=np.load(o/(name+'.npz'));v=d['v'];t=d['t']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=bpy.data.meshes.new(name)
    m.from_pydata(v.tolist(),[],t.tolist());m.update()
    assert not m.validate()
    c=m.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
    c.data.foreach_set('color',np.column_stack([d['c'],np.ones(len(v))]).astype('f').ravel())
    for f in m.polygons:f.use_smooth=True
    m.normals_split_custom_set_from_vertices(d['n'].tolist())
    a=bpy.data.objects.new(m.name,m);bpy.context.collection.objects.link(a);a.select_set(True)
    p=o/(name+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(p),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z',colors_type='SRGB')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(p))
    a,=bpy.context.selected_objects
    err=np.linalg.norm(np.array([a.matrix_world@x.co for x in a.data.vertices])-v,axis=1).max()
    assert err<.001 and len(a.data.polygons)==len(t) and a.data.has_custom_normals
    print(len(t),err)
    tiles[name]=dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),triangles=len(t),bounds=[v.min(0).tolist(),v.max(0).tolist()],error_m=float(err))
(o/'registration.json').write_text(json.dumps(dict(tiles=tiles)))
