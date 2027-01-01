"""Measure both approach lanes and planted meshes on the exported FBX."""
import bpy
import json
import numpy as np
import sys
from pathlib import Path
from mathutils.bvhtree import BVHTree

root=Path(sys.argv[-1]).resolve()
sys.path.insert(0,str(root/'Tests'))
from DawnSceneGeometry import fbx,glb
folder=root/'ArtSource/WindSea'
data=json.loads((folder/'Placement.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
v,t=fbx(folder/'WestChalk.fbx')
land=BVHTree.FromPolygons(v,t,all_triangles=True)
site=np.array(data['site'])*[1,-1,1]
a,b=fbx(folder/'OldLight0.fbx')
light=BVHTree.FromPolygons(a+site,b,all_triangles=True)


def height(x,y):
    hit=land.ray_cast((x,y,100),(0,0,-1),400)[0]
    assert hit is not None
    return hit.z


path=np.load(folder/'West.npz')['trail']
normal=np.gradient(path,axis=0)[:,::-1]*[1,-1]
normal/=np.linalg.norm(normal,axis=1,keepdims=True)
profiles=[]
for side in [-1.,-.52,0,.52,1.]:
    lane=path+normal*side
    z=np.array([height(x,y) for x,y in lane])
    grade=np.abs(np.diff(z))/np.linalg.norm(np.diff(lane,axis=0),axis=1)
    assert grade.max()<.46
    profiles.append(z)
profiles=np.array(profiles)
cross=abs(profiles[0]-profiles[-1])/2
assert cross.max()<.30
stairs=[]
for y in np.linspace(-.57,.57,11):
    z=[]
    for x in np.linspace(5.5,4.25,126):
        px,py=site[0]+x,site[1]+y
        p=light.ray_cast((px,py,site[2]+.7),(0,0,-1),2)[0]
        z.append(max(p.z if p else -999,height(px,py)))
    stairs.append(np.max(np.abs(np.diff(z))))
assert max(stairs)<.19
meshes=dict(glb(root/'ArtSource/V4/FirstLight_StaticMeshes.glb'))
contacts=[]
for row in data['roots']:
    v,_=meshes[row['mesh']]
    angle=np.deg2rad(row['yaw'])
    c,s=np.cos(angle),np.sin(angle)
    points=(v*row['scale'])@np.array([[c,s,0],[-s,c,0],[0,0,1]])+np.array(row['xyz'])*[1,-1,1]
    gap=[z-height(x,y) for x,y,z in points]
    contacts.append([min(gap),max(gap)])
foot,tip=np.array(contacts).T
print('PLANTS',foot.min(),foot.max(),tip.min(),sum(foot>.001))
assert foot.max()<.001 and tip.min()>.05
report=dict(instances=len(contacts),max_root_gap_m=float(foot.max()),max_embed_m=float(-foot.min()),
            min_visible_m=float(tip.min()),path_probes=int(profiles.size),
            max_cross_grade=float(cross.max()),max_step_m=float(max(stairs)),
            scope='Exported FBX and real V4 vertices, no native simulation')
print(report)
(folder/'SurfaceQA.json').write_text(json.dumps(report,indent=2))
