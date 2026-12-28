"""Run in Blender with the output path of Tests/Checkpoint.cpp after --."""
import sys, ast, math
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]/'ImportArt/Garden'
bpy.ops.wm.read_factory_settings(use_empty=True)
trees={}
for name in ('Meadow','Bridge','Forest','Stone','MoonGate','DewTower','Orrery'):
    bpy.ops.import_scene.fbx(filepath=str(root/(name+'.fbx')))
    mesh,=[obj for obj in bpy.context.selected_objects if obj.type=='MESH']
    trees[name]=BVHTree.FromPolygons([mesh.matrix_world@v.co for v in mesh.data.vertices],
                                     [tuple(f.vertices) for f in mesh.data.polygons])
assembly=ast.parse((root.parents[1]/'assemble.py').read_text())
relay,=[ast.literal_eval(n.value) for n in assembly.body if isinstance(n,ast.Assign)
        and getattr(n.targets[0],'id',None)=='RELAY_BASE']
x,y,z=relay
bpy.ops.import_scene.fbx(filepath=str(root/'Beacon.fbx'))
pad,=[obj for obj in bpy.context.selected_objects if obj.type=='MESH']
discs=BVHTree.FromPolygons([pad.matrix_world@v.co for v in pad.data.vertices],
                           [tuple(f.vertices) for f in pad.data.polygons])
top=discs.ray_cast((x/100,-y/100,15),(0,0,-1),15)[0]
assert top and abs(top.z*100-z)<.1,('Messenger base',relay,top)
points=[tuple(map(float,line.split()[1:])) for line in Path(sys.argv[-1]).read_text().splitlines()
        if line.startswith('anchor ')]
assert len(points)>=16
assert len([p for p in points if p[1]==y])==2
for east,south,up in points:
    # 42 cm messenger housing and 32 cm traveler radius plus margin.
    assert math.hypot(east-x,south-y)>80,('Occupied by messenger',east,south)
    base=(east/100,-south/100,up/100+.60)
    hits=[]
    for name in ('Meadow','Bridge'):
        pos,normal,_,distance=trees[name].ray_cast(base,(0,0,-1),1.2)
        if pos is not None:
            hits.append((distance,name,pos,normal))
    assert hits,base
    _,surface,pos,normal=min(hits)
    assert normal.z>.72,(base,surface,normal)
    for name,tree in trees.items():
        if name==surface:continue
        # Sample along the vertical capsule axis. Runtime UE sweeps are still required.
        for height in range(32,146,4):
            near=tree.find_nearest((pos.x,pos.y,pos.z+height/100),.33)
            assert near[0] is None,(base,name,near)
print('Checked',len(points),'landings against imported geometry')
