"""Only export body proxies from the local B05 file."""
import os
import bpy as b
for name in ['Cedar','Mint']:
    b.ops.object.select_all(action='DESELECT')
    body=b.data.objects[name+'.Body_Base']
    rig=body.find_armature()
    body.select_set(True)
    rig.select_set(True)
    for o in [body,rig]:o.location.x=0
    mat=b.data.materials.new(name+' Field')
    mat.diffuse_color=(.08,.24,.18,1) if name=='Cedar' else (.12,.41,.47,1)
    body.data.materials.append(mat)
    for f in body.data.polygons:
        if .34<f.center.z/body.dimensions.z<.824 and abs(f.center.x)<.205:
            f.material_index=len(body.data.materials)-1
    b.ops.export_scene.gltf(filepath=os.environ.get('WORLD','/workspace/World')+'/game/'+name+'.glb',use_selection=True,export_morph=False,export_animations=False)
