from pathlib import Path
import sys,json,bpy,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[-1]);sys.path.insert(0,str(p/'Tests'))
from DawnSceneGeometry import fbx
bpy.ops.wm.read_factory_settings(use_empty=True)
o=p/'ArtSource/DawnK'
v,t=fbx(o/'Wide.fbx')
tree=BVHTree.FromPolygons(v,t,all_triangles=True)
roots=np.vstack([np.array(m)[:,:3,3] for m in json.loads((o/'fringe.json').read_bytes()).values()])
depth=[tree.ray_cast((x,y,z+1),(0,0,-1),2)[0].z-z for x,y,z in roots]
assert np.max(np.abs(np.array(depth)-.035))<.001
report=dict(root_count=len(roots),embed_m=[min(depth),max(depth)],active_river={})
a=np.load(o/'Inside.npz')
j=np.load(p/'ArtSource/DawnJ/Inside.npz')
mask=(abs(a['v'][:,0])>=6)|(abs(a['v'][:,1])<=5)
assert np.allclose(a['v'][mask],j['v'][mask],atol=1e-6)
assert np.array_equal(a['t'],j['t'])
q=a['v'][a['t']]
assert np.min(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])[:,2])>0
for f in sorted((p/'ArtSource/RillFL13').glob('*.fbx')):
    source=o/f.name if (o/f.name).exists() else f
    v,t=fbx(source)
    report['active_river'][f.stem]=dict(vertices=len(v),east_m=[float(v[:,0].min()),float(v[:,0].max())])
report['physical_rows']=len(np.loadtxt(o/'physical.csv',delimiter=','))
print(report)
(p/'SurveyK/contacts.json').write_text(json.dumps(report,indent=2))
