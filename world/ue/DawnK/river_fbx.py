import sys,bpy,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from channel import root,out,bend,area
from mathutils import Vector
import json
spec={}
for name in ('Surface','Foam','Rapids'):
    f='RillFL13_'+name
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str((root/'RillFL13'/(f+'.fbx')).resolve()))
    a,=bpy.context.selected_objects
    m=a.data
    v=np.array([a.matrix_world@q.co for q in m.vertices])
    t=np.array([p.vertices[:]for p in m.polygons])
    x,y,z=v.T
    old=area(v,t);x[:]=bend(x,y)
    signed=area(v,t)
    print(f,'reversed',sum((old*signed<0)&(abs(old)>1e-6)))
    if name=='Surface':assert not np.any((old*signed<0)&(abs(old)>1e-6))
    inv=a.matrix_world.inverted()
    for point,q in zip(m.vertices,v):point.co=inv@Vector(q)
    m.update()
    dest=(out/(f+'.fbx')).resolve()
    bpy.ops.export_scene.fbx(filepath=str(dest),use_selection=True,bake_anim=False,axis_forward='-Y',axis_up='Z')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(dest))
    a,=bpy.context.selected_objects
    readback=np.array([a.matrix_world@q.co for q in a.data.vertices])
    err=np.linalg.norm(readback-v,axis=1).max()
    assert err<.001 and len(a.data.polygons)==len(t) and a.data.uv_layers
    spec[f]=dict(bounds=[v.min(0).tolist(),v.max(0).tolist()],error_m=err,triangles=len(t))
(out/'stream.json').write_text(json.dumps(spec,indent=2))
