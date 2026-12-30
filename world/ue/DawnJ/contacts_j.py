from pathlib import Path
import sys,json,bpy,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[-1]);sys.path.insert(0,str(p/'Tests'))
from DawnSceneGeometry import fbx
bpy.ops.wm.read_factory_settings(use_empty=True)
o=p/'ArtSource/DawnJ'
v,t=fbx(o/'Wide.fbx')
tree=BVHTree.FromPolygons(v,t,all_triangles=True)
roots=np.vstack([np.array(m)[:,:3,3] for m in json.loads((o/'fringe.json').read_bytes()).values()])
depth=[tree.ray_cast((x,y,z+1),(0,0,-1),2)[0].z-z for x,y,z in roots]
assert np.max(np.abs(np.array(depth)-.035))<.001
report=dict(root_count=len(roots),embed_m=[min(depth),max(depth)],active_river={})
g=np.load(p/'ArtSource/CreekV4/Grade_R2_GuardedV4_geometry.npz')
r=np.load(o/'Inside.npz')
delta=r['v'].copy();delta[:,2]-=g['vertices_m'][:,2]
changes=BVHTree.FromPolygons(delta,r['t'],all_triangles=True)
for f in sorted((p/'ArtSource/RillFL13').glob('*.fbx')):
 v,t=fbx(f)
 margin=np.minimum(64-np.abs(v[:,0]),80-np.abs(v[:,1]-32))
 report['active_river'][f.stem]=dict(vertices=len(v),min_edge_m=float(margin.min()),nearest=v[margin.argmin()].tolist())
 dz=max(abs(changes.ray_cast((x,y,40),(0,0,-1),80)[0].z) for x,y,z in v)
 assert dz < .001
 report["active_river"][f.stem]["max_abs_ground_delta_m"]=dz
print(report)
(p/'SurveyJ/contacts.json').write_text(json.dumps(report,indent=2))
