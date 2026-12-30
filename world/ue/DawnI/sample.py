from pathlib import Path
import sys,numpy as np,bpy
from mathutils.bvhtree import BVHTree
p=Path(sys.argv[-1]);sys.path.insert(0,str(p/'Tests'))
from DawnSceneGeometry import fbx,join
bpy.ops.wm.read_factory_settings(use_empty=True)
def tree(parts):return BVHTree.FromPolygons(*join(parts),all_triangles=True)
w=tree([fbx(p/f'ArtSource/RillFL13/RillFL13_{k}.fbx') for k in ('Surface','Rapids')])
b=tree([fbx(p/'ArtSource/CreekV4/SM_G421_GuardedMeadow.fbx')])
x=np.arange(128)*.125-7.9375;y=82-(np.arange(1024)+.5)*.125
z=np.full((1024,128,2),np.nan)
for i,n in enumerate(y):
 for j,e in enumerate(x):
    for k,t in enumerate((w,b)):
        hit=t.ray_cast((e,n,60),(0,0,-1),120)[0]
        if hit:z[i,j,k]=hit.z
np.save(p/'I_Rays.npy',z)
print(np.nanmin(z,(0,1)),np.nanmax(z,(0,1)),np.sum(z[:,:,0]>z[:,:,1]))
