"""Run on B05 in a disposable Blender session. Never saves the blend."""
import bpy
from pathlib import Path
from math import sin, cos, tau
out = Path(__file__).resolve().parent / 'ImportArt/Travelers'
out.mkdir(parents=True,exist_ok=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 31
for name in ('Cedar','Mint'):
    bpy.ops.object.select_all(action='DESELECT')
    mesh = bpy.data.objects[name+'.Body_Base']
    rig = mesh.find_armature()
    for obj in (mesh,rig):
        obj.location.x = 0
        obj.select_set(True)
    bpy.context.view_layer.objects.active = rig
    # Color blocking for the fitting layer only. Keep old clothing out.
    suit = bpy.data.materials.new(name+'Fitting')
    suit.diffuse_color = (.06,.19,.14,1) if name=='Cedar' else (.09,.34,.44,1)
    mesh.data.materials.append(suit)
    for face in mesh.data.polygons:
        if .34 < face.center.z/mesh.dimensions.z < .82 and abs(face.center.x)<.21:
            face.material_index = len(mesh.data.materials)-1
    rig.animation_data_clear()
    for i in range(31):
        t = i*tau/30
        for side, sign in [('L',1),('R',-1)]:
            swing = sign*cos(t)
            for joint,angle in [('thigh',.43*swing),('calf',-.08-.59*max(0,sign*sin(t))),
                                ('upperarm',-.29*swing),('forearm',.24),('foot',-.12*swing)]:
                bone = rig.pose.bones[joint+'.'+side]
                bone.rotation_mode='XYZ'
                bone.rotation_euler.x=angle
                bone.keyframe_insert('rotation_euler',frame=i+1)
    rig.animation_data.action.name=name+'Stride'
    scene.frame_set(1)
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),use_selection=True,
        axis_forward='Y',axis_up='Z',use_mesh_modifiers=False,add_leaf_bones=False,bake_anim=True,
        bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,
        bake_anim_simplify_factor=0,mesh_smooth_type='FACE')
