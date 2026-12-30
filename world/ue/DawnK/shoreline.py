"""Sample physical intersections of the exported water surface and the actual bed."""
from pathlib import Path
import sys,bpy,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path.cwd()/'Tests'))
from DawnSceneGeometry import fbx,join
o=Path.cwd()/'ArtSource/DawnK'
def tree(names):return BVHTree.FromPolygons(*join([fbx(o/(name+'.fbx'))for name in names]),all_triangles=True)
w=tree(['RillFL13_Surface','RillFL13_Rapids'])
b=tree(['Inside'])
def wet(x,y):
    q=w.ray_cast((x,y,60),(0,0,-1),120)[0]
    return q is not None and q.z>b.ray_cast((x,y,60),(0,0,-1),120)[0].z
ys,left,right=np.loadtxt(o/'shore.csv',delimiter=',',skiprows=1).T
def banks(y):
    l,r=np.interp(y,ys,left),np.interp(y,ys,right)
    if not (-38<y<75) or -5<=y<=5:return l,r
    def find(x,side):
        lo,hi=x-side*.34,x+side*.34
        assert wet(lo,y) and not wet(hi,y),(x,y)
        for _ in range(17):
            mid=(lo+hi)/2
            if wet(mid,y):lo=mid
            else:hi=mid
        return (lo+hi)/2
    return find(l,-1),find(r,1)
Y=np.unique(np.r_[ys,np.arange(-37.9375,75,.125)])
table=np.array([[y,*banks(y)] for y in Y])
np.savetxt(o/'physical.csv',table,delimiter=',',fmt='%.9f')
a=np.load(o/'Rays.npy')
y,l,r=table.T
Y=82-(np.arange(1024)+.5)*.125;X=np.arange(128)*.125-7.9375
inside=(X>np.interp(Y,y,l)[:,None])&(X<np.interp(Y,y,r)[:,None])&((Y>=y[0])&(Y<=y[-1]))[:,None]
i,j=np.where((a[:,:,0]>a[:,:,1])!=inside)
print('samples',len(table),'mismatches',len(i))
assert not len(i)
